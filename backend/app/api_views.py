import json
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.db import OperationalError, connection, transaction
from django.db.models import Q
from django.middleware.csrf import get_token, rotate_token
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

from .classes.Categoria import Categoria
from .classes.Conta import CartaoCredito, Carteira, Conta, ContaCorrente, Investimento, Outro, Poupanca
from .classes.MetaFinanceira import MetaFinanceira
from .classes.Orcamento import Orcamento
from .classes.Transacao import (
    EXPENSE_CATEGORIES, INCOME_CATEGORY, Despesa, Receita, Transacao,
    TransacaoInvalida, Transferencia,
)
from .classes.Usuario import Usuario

TRANSACTION_MODELS = {
    "income": Receita, "expense": Despesa, "transfer": Transferencia, "bill-payment": Transferencia,
}
PASSWORD_HASH = PasswordHash((Argon2Hasher(),))


def error(status, code, message, fields=None):
    payload = {"error": {"code": code, "message": message}}
    if fields:
        payload["error"]["fields"] = fields
    return JsonResponse(payload, status=status)


@never_cache
def csrf_failure(request, reason=""):
    return error(403, "csrf_failed", "The request expired. Refresh the page and try again.")


def signed_in_user(request):
    user_id = request.session.get("finance_user_id")
    if user_id is None:
        return None
    return Usuario.objects.filter(pk=user_id).first()


def require_user(request):
    user = signed_in_user(request)
    return (user, None) if user else (None, error(401, "authentication_required", "Sign in to continue."))


def json_object(request):
    if request.content_type != "application/json":
        return None
    try:
        value = json.loads(request.body)
    except (ValueError, RecursionError):
        return None
    return value if isinstance(value, dict) else None


def cents(value):
    return int((Decimal(value) * 100).quantize(Decimal("1")))


def money(value):
    try:
        return (Decimal(value) / 100).quantize(Decimal("0.01"))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Enter a valid amount.") from None


def user_data(user):
    return {"id": str(user.pk), "displayName": user.nome or user.login}


ACCOUNT_MODELS = {
    "wallet": Carteira,
    "checking": ContaCorrente,
    "savings": Poupanca,
    "credit-card": CartaoCredito,
    "investment": Investimento,
    "other": Outro,
}
ACCOUNT_RELATIONS = {kind: model._meta.model_name for kind, model in ACCOUNT_MODELS.items()}

# Campos decimais chegam em centavos ou centésimos de ponto percentual.
ACCOUNT_LIMIT = ("limit", "limite", 100, 0, 999_999_999_999, "Enter a valid account limit.")
ACCOUNT_YIELD = (
    "yieldRate", "taxa_rendimento", 100, -99_999, 99_999,
    "Enter a yield rate between -999.99% and 999.99%.",
)
ACCOUNT_TYPE_FIELDS = {
    "checking": (ACCOUNT_LIMIT,),
    "savings": (ACCOUNT_YIELD,),
    "investment": (ACCOUNT_YIELD,),
    "credit-card": (
        ACCOUNT_LIMIT,
        ("statementClosingDay", "dia_fechamento", 1, 1, 31, "Enter a statement closing day from 1 to 31."),
        ("statementDueDay", "dia_vencimento", 1, 1, 31, "Enter a payment due day from 1 to 31."),
    ),
}


def account_data(account):
    kind = next(
        (kind for kind, relation in ACCOUNT_RELATIONS.items() if getattr(account, relation, None)),
        "other",
    )
    data = {
        "id": str(account.pk), "name": account.nome, "description": account.descricao,
        "type": kind,
    }
    if kind == "credit-card":
        card = account.cartaocredito
        data.update(
            balance=None, isDefault=False,
            creditLimit=cents(card.limite) if card.limite is not None else None,
            availableCredit=cents(card.limite_disponivel) if card.limite_disponivel is not None else None,
            billDue=cents(max(0, card.valor_fatura)),
        )
    else:
        data.update(balance=cents(account.saldo), isDefault=account.padrao)
    return data


def account_type_details(kind, body):
    details, errors = {}, {}
    for key, field, scale, minimum, maximum, message in ACCOUNT_TYPE_FIELDS.get(kind, ()):
        value = body.get(key)
        if value is None:
            continue
        if type(value) is not int or not minimum <= value <= maximum:
            errors[key] = message
        else:
            details[field] = money(value) if scale == 100 else value
    return details, errors


def transaction_kind(entry):
    transfer = getattr(entry, "transferencia", None)
    if transfer is not None:
        return "bill-payment" if transfer.pagamento_fatura else "transfer"
    if getattr(entry, "receita", None) is not None:
        return "income"
    if getattr(entry, "despesa", None) is not None:
        return "expense"
    return None


def transaction_data(entry):
    kind = transaction_kind(entry)
    category = {
        "transfer": "Transfer", "bill-payment": "Credit card bill payment",
    }.get(kind, entry.categoria.nome if entry.categoria else INCOME_CATEGORY)
    return {
        "id": str(entry.pk), "name": entry.descricao,
        "kind": kind or "expense",
        "category": category,
        "date": entry.data.isoformat(), "amount": cents(entry.valor),
        "goal": {"id": str(entry.meta_id), "name": entry.meta.nome} if entry.meta_id else None,
    }


def goal_data(goal):
    return {
        "id": str(goal.pk), "name": goal.nome, "description": "",
        "saved": cents(goal.valor_atual), "target": cents(goal.valor_alvo),
        "accountId": str(goal.conta_id), "accountName": goal.conta.nome,
    }


@never_cache
@require_http_methods(["GET"])
def csrf_token(request):
    return JsonResponse({"csrfToken": get_token(request)})


@never_cache
@require_http_methods(["POST"])
def sign_in(request):
    body = json_object(request)
    if body is None:
        return error(400, "validation_error", "Send a valid JSON object.", {"body": "Invalid JSON."})
    username = body.get("username")
    password = body.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return error(400, "validation_error", "Check the submitted values.", {"username": "Enter your username.", "password": "Enter your password."})
    user = Usuario.objects.filter(login=username.strip()).first()
    if not user or not user.senha_hash:
        return error(401, "invalid_credentials", "Check your username and password.")
    try:
        valid = PASSWORD_HASH.verify(password, user.senha_hash)
    except (ValueError, TypeError):
        valid = False
    if not valid:
        return error(401, "invalid_credentials", "Check your username and password.")
    request.session.cycle_key()
    request.session["finance_user_id"] = user.pk
    return JsonResponse({"user": user_data(user)})


REGISTRATION_FIELDS = {
    "nome": (150, "Enter your full name."),
    "cpf": (14, "Enter a CPF of up to 14 characters."),
    "login": (150, "Enter a username or email address."),
    "email": (254, "Enter a valid email address."),
    "telefone": (20, "Enter a phone number of up to 20 characters."),
    "data_nascimento": (10, "Enter a valid date of birth."),
    "senha": (256, "Enter a password of 11 to 256 characters."),
}


def registration_closed():
    return error(409, "registration_closed", "Setup is complete. Sign in to continue.")


@never_cache
@require_http_methods(["POST"])
def register_first_user(request):
    body = json_object(request)
    if body is None:
        return error(400, "validation_error", "Send a valid JSON object.")

    data = {field: body.get(field, "") for field in REGISTRATION_FIELDS}
    fields = {
        field: message for field, (length, message) in REGISTRATION_FIELDS.items()
        if not isinstance(data[field], str) or len(data[field]) > length
    }
    if fields:
        return error(400, "validation_error", "Check the submitted values.", fields)
    data["data_nascimento"] = data["data_nascimento"] or None

    try:
        with transaction.atomic():
            if Usuario.objects.exists():
                return registration_closed()
            user = Usuario.adicionarConta(**data)
    except ValidationError as exc:
        fields = {
            field: REGISTRATION_FIELDS[field][1]
            for field in exc.message_dict if field in REGISTRATION_FIELDS
        }
        return error(400, "validation_error", "Check the submitted values.", fields)
    except OperationalError as exc:
        # SQLite can reject a concurrent setup request when it tries to promote its read to a write.
        if connection.vendor != "sqlite" or "database is locked" not in str(exc):
            raise
        if Usuario.objects.exists():
            return registration_closed()
        return error(503, "setup_busy", "Setup is busy. Try again.")

    request.session.cycle_key()
    request.session["finance_user_id"] = user.pk
    rotate_token(request)
    return JsonResponse({"user": user_data(user)}, status=201)


@never_cache
@require_http_methods(["POST"])
def sign_out(request):
    request.session.flush()
    return HttpResponse(status=204)


def entry_queryset(user):
    return (
        Transacao.objects.filter(usuario=user)
        .select_related("categoria", "meta", "receita", "despesa", "transferencia")
        .order_by("-data", "-pk")
    )


def parse_month(value, today):
    if value is None:
        return today.replace(day=1)
    month = date.fromisoformat(value + "-01")
    if month.isoformat()[:7] != value or month > today:
        raise ValueError
    return month


def month_error():
    return error(400, "validation_error", "Check the submitted values.", {
        "month": "Choose a valid month on or before the current month.",
    })


def shift_month(month, offset):
    index = (month.year - 1) * 12 + month.month - 1 + offset
    if index < 0:
        return None
    year, zero_based_month = divmod(index, 12)
    return date(year + 1, zero_based_month + 1, 1)


def month_entries(entries, month):
    return entries.filter(data__gte=month, data__lt=shift_month(month, 1))


@never_cache
@require_http_methods(["GET"])
def dashboard(request):
    user, failure = require_user(request)
    if failure:
        if not Usuario.objects.exists():
            return error(401, "registration_required", "Create your first user account.")
        return failure
    today = timezone.localdate()
    period = request.GET.get("period", "Month")
    if period not in ("Week", "Month", "Year"):
        return error(400, "validation_error", "Check the submitted values.", {"period": "Choose Week, Month, or Year."})
    try:
        month = parse_month(request.GET.get("month"), today)
    except ValueError:
        return month_error()
    accounts_qs = (
        Conta.objects.filter(usuario=user, ativa=True)
        .select_related(*ACCOUNT_RELATIONS.values())
        .order_by("-padrao", "pk")
    )
    account_rows = [account_data(account) for account in accounts_qs]
    entries = entry_queryset(user)
    anchor = min(today, shift_month(month, 1) - timedelta(days=1))
    current_entries = month_entries(entries, month).filter(data__lte=anchor)
    income = sum(cents(row.valor) for row in current_entries if transaction_kind(row) == "income")
    expenses = sum(cents(row.valor) for row in current_entries if transaction_kind(row) == "expense")
    previous_month = shift_month(month, -1)
    prior_income = sum(
        cents(row.valor) for row in month_entries(entries, previous_month) if transaction_kind(row) == "income"
    ) if previous_month else 0
    categories = {name: category for name, category in ((name, Categoria.objects.filter(nome=name).first()) for name in EXPENSE_CATEGORIES)}
    budgets = []
    total_limit = 0
    for name in EXPENSE_CATEGORIES:
        category = categories[name]
        budget = Orcamento.objects.filter(usuario=user, categoria=category, mes=month.month, ano=month.year).first() if category else None
        spent = sum(cents(row.valor) for row in current_entries if transaction_kind(row) == "expense" and row.categoria_id == getattr(category, "pk", None))
        limit = cents(budget.valor_limite) if budget else 0
        total_limit += limit
        budgets.append({"name": name, "spent": spent, "limit": limit})

    goals = [
        goal_data(goal)
        for goal in MetaFinanceira.objects.filter(usuario=user).select_related("conta").order_by("pk")
    ]

    if period == "Week":
        start = anchor - timedelta(days=anchor.weekday())
        buckets = [start + timedelta(days=i) for i in range(7)]
        labels = [day.strftime("%a") for day in buckets]
    elif period == "Month":
        buckets = [bucket for offset in range(-5, 1) if (bucket := shift_month(month, offset))]
        labels = [day.strftime("%b") for day in buckets]
    else:
        buckets = [date(year, 1, 1) for year in range(max(1, month.year - 4), month.year + 1)]
        labels = [str(day.year) for day in buckets]
    flow = []
    for bucket, label in zip(buckets, labels):
        if period == "Week":
            selected = entries.filter(data=bucket)
        elif period == "Month":
            selected = month_entries(entries, bucket)
        else:
            selected = entries.filter(data__year=bucket.year)
        selected = selected.filter(data__lte=anchor)
        flow.append({
            "label": label,
            "income": sum(cents(row.valor) for row in selected if transaction_kind(row) == "income"),
            "expenses": sum(cents(row.valor) for row in selected if transaction_kind(row) == "expense"),
        })

    return JsonResponse({
        "user": user_data(user), "month": month.isoformat()[:7], "period": period,
        "summary": {
            "balance": sum(row["balance"] or 0 for row in account_rows), "income": income, "expenses": expenses,
            "netCashFlow": income - expenses, "budgetLimit": total_limit,
            "remainingBudget": total_limit - expenses,
            "incomeGrowth": round((income - prior_income) / prior_income * 100, 1) if prior_income else None,
        },
        "accounts": account_rows, "budgets": budgets, "goals": goals, "cashFlow": flow,
        "recentTransactions": [transaction_data(row) for row in current_entries[:4]],
    })


def account_details(body):
    name, description = body.get("name"), body.get("description", "")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 100:
        return None, {"name": "Enter an account name of up to 100 characters."}
    if not isinstance(description, str) or len(description) > 200:
        return None, {"description": "Enter a description of up to 200 characters."}
    return {"nome": name.strip(), "descricao": description.strip()}, None


@never_cache
@require_http_methods(["PUT"])
@transaction.atomic
def update_account(request, account_id):
    user, failure = require_user(request)
    if failure:
        return failure
    body = json_object(request)
    if body is None:
        return error(400, "validation_error", "Send a valid JSON object.")
    details, fields = account_details(body)
    if fields:
        return error(400, "validation_error", "Check the submitted values.", fields)
    owned = Conta.objects.filter(pk=account_id, usuario=user, ativa=True)
    account = owned.select_for_update().first()
    if account is None:
        return error(404, "account_not_found", "Account not found.")
    if "limit" in body and hasattr(account, "cartaocredito"):
        card_details, fields = account_type_details("credit-card", {"limit": body["limit"]})
        if fields or "limite" not in card_details:
            return error(400, "validation_error", "Check the submitted values.", {
                "limit": "Enter a valid credit limit.",
            })
        CartaoCredito.objects.filter(pk=account.pk).update(limite=card_details["limite"])
    owned.update(**details)
    return HttpResponse(status=204)


@never_cache
@require_http_methods(["POST"])
def accounts(request):
    user, failure = require_user(request)
    if failure:
        return failure
    body = json_object(request)
    if body is None:
        return error(400, "validation_error", "Send a valid JSON object.", {"body": "Invalid JSON."})
    details, fields = account_details(body)
    if fields:
        return error(400, "validation_error", "Check the submitted values.", fields)
    kind = body.get("type", "other")
    if not isinstance(kind, str) or kind not in ACCOUNT_MODELS:
        return error(400, "validation_error", "Choose an account type.", {"type": "Choose an account type."})
    type_details, fields = account_type_details(kind, body)
    if fields:
        return error(400, "validation_error", "Check the submitted values.", fields)
    try:
        opening = money(body.get("openingBalance", 0))
    except (ValueError, InvalidOperation):
        return error(400, "validation_error", "Check the submitted values.", {"openingBalance": "Enter a valid balance."})
    is_card = kind == "credit-card"
    if is_card:
        if "limite" not in type_details:
            return error(400, "validation_error", "Check the submitted values.", {"limit": "Enter a valid credit limit."})
        if opening != 0:
            return error(400, "validation_error", "Credit cards do not have an opening balance.")
    account = ACCOUNT_MODELS[kind].objects.create(
        usuario=user, saldo=None if is_card else opening,
        padrao=not is_card and not Conta.objects.filter(usuario=user, padrao=True, ativa=True).exists(),
        **details,
        **type_details,
    )
    return JsonResponse(account_data(account), status=201)


@never_cache
@require_http_methods(["GET", "POST"])
def transactions(request):
    user, failure = require_user(request)
    if failure:
        return failure
    if request.method == "GET":
        query = request.GET.get("q", "").strip()
        try:
            today = timezone.localdate()
            month = parse_month(request.GET.get("month"), today)
        except ValueError:
            return month_error()
        try:
            page = max(1, int(request.GET.get("page", "1")))
        except ValueError:
            return error(400, "validation_error", "Check the submitted values.", {"page": "Enter a positive page number."})
        records = month_entries(entry_queryset(user), month).filter(data__lte=today)
        if query:
            records = records.filter(
                Q(descricao__icontains=query) | Q(categoria__nome__icontains=query) |
                Q(meta__nome__icontains=query)
            )
        start = (page - 1) * 25
        rows = list(records[start:start + 26])
        return JsonResponse({"items": [transaction_data(row) for row in rows[:25]], "page": page, "hasMore": len(rows) > 25})

    body = json_object(request)
    if body is None:
        return error(400, "validation_error", "Send a valid JSON object.", {"body": "Invalid JSON."})
    kind = body.get("kind")
    if not isinstance(kind, str) or kind not in TRANSACTION_MODELS:
        return error(400, "validation_error", "Check the submitted values.", {
            "kind": "Choose income, expense, transfer, or a credit card bill payment.",
        })
    row = Transferencia(pagamento_fatura=True) if kind == "bill-payment" else TRANSACTION_MODELS[kind]()
    try:
        row.registrar_solicitacao(user, body)
    except TransacaoInvalida as exc:
        return error(exc.status, exc.code, str(exc), exc.fields)
    return JsonResponse(transaction_data(row), status=201)


@never_cache
@require_http_methods(["POST"])
def goals(request):
    user, failure = require_user(request)
    if failure:
        return failure
    body = json_object(request)
    if body is None:
        return error(400, "validation_error", "Send a valid JSON object.", {"body": "Invalid JSON."})
    name, target = body.get("name"), body.get("target")
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 120:
        return error(400, "validation_error", "Check the submitted values.", {"name": "Enter a goal name."})
    if type(target) is not int or not 1 <= target <= 10_000_000_000:
        return error(400, "validation_error", "Check the submitted values.", {"target": "Enter a valid savings target."})
    if body.get("saved", 0) != 0:
        return error(400, "validation_error", "Fund this goal with a transfer to its savings account.")
    goal = MetaFinanceira.criar_com_poupanca(
        usuario=user, nome=name.strip(), valor_alvo=money(target),
        data_limite=timezone.localdate() + timedelta(days=365),
    )
    return JsonResponse(goal_data(goal), status=201)


@never_cache
@require_http_methods(["PUT"])
def budgets(request, month):
    user, failure = require_user(request)
    if failure:
        return failure
    try:
        parsed = parse_month(month, timezone.localdate())
    except ValueError:
        return month_error()
    body = json_object(request)
    limits = body.get("limits") if body else None
    if not isinstance(limits, list) or len(limits) != len(EXPENSE_CATEGORIES):
        return error(400, "validation_error", "Check the submitted values.", {"limits": "Send one limit per expense category."})
    supplied = {}
    for item in limits:
        if not isinstance(item, dict) or item.get("name") not in EXPENSE_CATEGORIES or item["name"] in supplied:
            return error(400, "validation_error", "Check the submitted values.", {"limits": "Send each category exactly once."})
        try:
            value = money(item.get("limit"))
        except (ValueError, InvalidOperation):
            value = Decimal("0")
        if value <= 0:
            return error(400, "validation_error", "Check the submitted values.", {item["name"]: "Enter a positive budget limit."})
        supplied[item["name"]] = value
    for name, value in supplied.items():
        category = Categoria.resolver(name, "expense")
        Orcamento.objects.filter(usuario=user, mes=parsed.month, ano=parsed.year, categoria=category).delete()
        Orcamento.objects.create(usuario=user, mes=parsed.month, ano=parsed.year, categoria=category, valor_limite=value)
    return JsonResponse({"month": month, "budgets": [{"name": name, "limit": cents(value)} for name, value in supplied.items()]})
