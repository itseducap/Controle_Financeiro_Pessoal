<script setup lang="ts">
const props = defineProps<{
  mode: 'date' | 'month'
  label: string
  max: string
  disabled?: boolean
}>()
const model = defineModel<string>({ required: true })
const { language, t } = useLanguage()
const id = useId()
const root = ref<HTMLElement>()
const trigger = ref<HTMLButtonElement>()
const picker = ref<HTMLElement>()
const isOpen = ref(false)
const monthView = ref(props.mode === 'month')
const year = ref(1)
const month = ref(1)
const active = ref('')
const position = ref<Record<string, string>>({})
const calendarSupported =
  typeof HTMLElement !== 'undefined' && 'showPopover' in HTMLElement.prototype
const pad = (value: number, length = 2) => String(value).padStart(length, '0')
const isoMonth = (y: number, m: number) => `${pad(y, 4)}-${pad(m)}`
const utc = (value: string) => new Date(`${value.length === 7 ? value + '-01' : value}T12:00:00Z`)

const formats = computed(() => ({
  full: new Intl.DateTimeFormat(language.value, { dateStyle: 'full', timeZone: 'UTC' }),
  date: new Intl.DateTimeFormat(language.value, { dateStyle: 'medium', timeZone: 'UTC' }),
  month: new Intl.DateTimeFormat(language.value, {
    month: 'long',
    year: 'numeric',
    timeZone: 'UTC',
  }),
  shortMonth: new Intl.DateTimeFormat(language.value, { month: 'short', timeZone: 'UTC' }),
  weekday: new Intl.DateTimeFormat(language.value, { weekday: 'short', timeZone: 'UTC' }),
}))
const visibleMonth = computed(() => isoMonth(year.value, month.value))
const monthTitle = computed(() => formats.value.month.format(utc(visibleMonth.value)))
const triggerText = computed(() =>
  (props.mode === 'month' ? formats.value.month : formats.value.date).format(utc(model.value)),
)
const weekdays = computed(() =>
  Array.from({ length: 7 }, (_, index) =>
    formats.value.weekday.format(utc(`2024-01-0${index + 1}`)),
  ),
)
const leadingDays = computed(() => (utc(visibleMonth.value).getUTCDay() + 6) % 7)
const items = computed(() => {
  if (monthView.value) {
    return Array.from({ length: 12 }, (_, index) => {
      const value = isoMonth(year.value, index + 1)
      return {
        value,
        label: formats.value.shortMonth.format(utc(value)),
        name: formats.value.month.format(utc(value)),
        disabled: value > props.max.slice(0, 7),
      }
    })
  }
  const end = utc(visibleMonth.value)
  end.setUTCMonth(end.getUTCMonth() + 1, 0)
  return Array.from({ length: end.getUTCDate() }, (_, index) => {
    const value = `${visibleMonth.value}-${pad(index + 1)}`
    return {
      value,
      label: String(index + 1),
      name: formats.value.full.format(utc(value)),
      disabled: value > props.max,
    }
  })
})
const canGoBack = computed(() => year.value > 1 || (!monthView.value && month.value > 1))
const canGoForward = computed(() =>
  monthView.value
    ? year.value < Number(props.max.slice(0, 4))
    : visibleMonth.value < props.max.slice(0, 7),
)

function focusCell(preferred: string = model.value, last = false) {
  const enabled = items.value.filter((item) => !item.disabled)
  active.value =
    enabled.find((item) => item.value === preferred)?.value ??
    (last ? enabled.at(-1)?.value : enabled[0]?.value) ??
    ''
  void nextTick(() => {
    const panel = picker.value
    const cell = panel?.querySelector<HTMLElement>('[data-calendar-active]')
    if (!panel || !cell) return
    cell.focus({ preventScroll: true })
    const cellBounds = cell.getBoundingClientRect()
    const panelBounds = panel.getBoundingClientRect()
    if (cellBounds.top < panelBounds.top) panel.scrollTop -= panelBounds.top - cellBounds.top
    else if (cellBounds.bottom > panelBounds.bottom)
      panel.scrollTop += cellBounds.bottom - panelBounds.bottom
  })
}

function place(reveal = false) {
  if (!trigger.value) return
  const viewport = window.visualViewport
  const bottom = (viewport?.offsetTop ?? 0) + (viewport?.height ?? window.innerHeight)
  const leftEdge = viewport?.offsetLeft ?? 0
  const width = viewport?.width ?? window.innerWidth
  let bounds = trigger.value.getBoundingClientRect()
  const targetWidth = Number.parseFloat(
    getComputedStyle(trigger.value).getPropertyValue('--calendar-width'),
  )
  const gap = Number.parseFloat(getComputedStyle(trigger.value).getPropertyValue('--calendar-edge'))
  if (reveal && bottom - bounds.bottom < targetWidth) {
    trigger.value.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' })
    bounds = trigger.value.getBoundingClientRect()
  }
  const pickerWidth = Math.min(targetWidth, width - 2 * gap)
  position.value = {
    top: `${bounds.bottom}px`,
    left: `${Math.max(leftEdge + gap, Math.min(bounds.left, leftEdge + width - pickerWidth - gap))}px`,
    width: `${pickerWidth}px`,
    '--calendar-available-height': `${Math.max(0, bottom - bounds.bottom - gap)}px`,
  }
}

function close(restore = false) {
  if (!isOpen.value) return
  isOpen.value = false
  picker.value?.hidePopover()
  if (restore) trigger.value?.focus({ preventScroll: true })
}

function toggle() {
  if (isOpen.value) return close(true)
  if (!picker.value || props.disabled) return
  year.value = Number(model.value.slice(0, 4))
  month.value = Number(model.value.slice(5, 7))
  monthView.value = props.mode === 'month'
  place(true)
  picker.value.showPopover()
  isOpen.value = true
  focusCell()
}

function step(direction: number) {
  if (direction < 0 ? !canGoBack.value : !canGoForward.value) return
  if (monthView.value) year.value += direction
  else {
    const next = utc(visibleMonth.value)
    next.setUTCMonth(next.getUTCMonth() + direction)
    year.value = next.getUTCFullYear()
    month.value = next.getUTCMonth() + 1
  }
  const previous = active.value
  const preferred = monthView.value
    ? `${pad(year.value, 4)}${previous.slice(4)}`
    : `${visibleMonth.value}${previous.slice(7)}`
  const enabled = items.value.filter((item) => !item.disabled)
  active.value =
    enabled.find((item) => item.value === preferred)?.value ??
    (direction > 0 ? enabled[0]?.value : enabled.at(-1)?.value) ??
    ''
}

function choose(value: string) {
  if (props.mode === 'date' && monthView.value) {
    month.value = Number(value.slice(5, 7))
    monthView.value = false
    focusCell()
    return
  }
  model.value = value
  close(true)
}

function showMonthGrid() {
  monthView.value = true
  focusCell(visibleMonth.value)
}

function onKeys(event: KeyboardEvent) {
  if (!isOpen.value) return
  if (event.key === 'Escape') {
    event.preventDefault()
    event.stopPropagation()
    close(true)
    return
  }
  if (!(event.target instanceof HTMLElement) || !event.target.hasAttribute('data-calendar-value'))
    return
  const stride = monthView.value ? 3 : 7
  const offsets: Record<string, number> = {
    ArrowLeft: -1,
    ArrowRight: 1,
    ArrowUp: -stride,
    ArrowDown: stride,
  }
  const offset = offsets[event.key]
  if (offset === undefined && event.key !== 'Home' && event.key !== 'End') return
  event.preventDefault()
  const enabled = items.value.filter((item) => !item.disabled)
  const index = enabled.findIndex((item) => item.value === active.value)
  const target =
    event.key === 'Home'
      ? enabled[0]
      : event.key === 'End'
        ? enabled.at(-1)
        : enabled[Math.max(0, Math.min(enabled.length - 1, index + (offset ?? 0)))]
  if (target) focusCell(target.value)
}

function onOutside(event: PointerEvent) {
  if (event.target instanceof Node && !root.value?.contains(event.target)) close()
}
function onFocusOut(event: FocusEvent) {
  if (event.relatedTarget instanceof Node && !root.value?.contains(event.relatedTarget)) close()
}
function reposition(event: Event) {
  if (isOpen.value && event.target !== picker.value) place()
}
function openNative(event: MouseEvent) {
  const input = event.currentTarget
  if (input instanceof HTMLInputElement && !input.disabled && input.showPicker) {
    try {
      input.showPicker()
    } catch {
      /* Keep native editing available. */
    }
  }
}

function selectNative(event: Event) {
  const input = event.currentTarget as HTMLInputElement
  const value = input.value
  const expected = props.mode === 'month' ? 7 : 10
  const parsed = value.length === expected ? utc(value) : null
  if (
    parsed &&
    Number.isFinite(parsed.getTime()) &&
    parsed.toISOString().slice(0, expected) === value &&
    value <= props.max &&
    value >= '0001'
  ) {
    model.value = value
  } else input.value = model.value
}

watch(
  () => props.disabled,
  (disabled) => {
    if (disabled) close()
  },
)
onMounted(() => {
  document.addEventListener('pointerdown', onOutside, true)
  window.addEventListener('scroll', reposition, true)
  window.addEventListener('resize', reposition)
  window.visualViewport?.addEventListener('resize', reposition)
})
onBeforeUnmount(() => {
  document.removeEventListener('pointerdown', onOutside, true)
  window.removeEventListener('scroll', reposition, true)
  window.removeEventListener('resize', reposition)
  window.visualViewport?.removeEventListener('resize', reposition)
})
</script>

<template>
  <div
    v-if="calendarSupported"
    ref="root"
    class="orbit-calendar"
    @focusout="onFocusOut"
    @keydown="onKeys"
  >
    <button
      ref="trigger"
      type="button"
      class="orbit-select-trigger orbit-calendar-trigger"
      :class="{ 'month-label': mode === 'month' }"
      :aria-label="`${label}: ${triggerText}`"
      aria-haspopup="dialog"
      :aria-expanded="isOpen"
      :aria-controls="id"
      :disabled="disabled"
      @click="toggle"
    >
      <span>{{ triggerText }}</span>
      <AppIcon name="calendar" :size="18" />
    </button>
    <div
      :id="id"
      ref="picker"
      popover="manual"
      class="orbit-calendar-picker"
      role="dialog"
      :aria-label="label"
      :style="position"
    >
      <div class="orbit-calendar-heading">
        <button
          type="button"
          class="icon-button"
          :disabled="!canGoBack"
          :aria-label="t(monthView ? 'Previous year' : 'Previous month')"
          @click="step(-1)"
        >
          <AppIcon name="chevron-left" :size="18" />
        </button>
        <button
          v-if="!monthView"
          type="button"
          class="orbit-calendar-title"
          :aria-label="`${t('Choose month and year')}: ${monthTitle}`"
          @click="showMonthGrid"
        >
          {{ monthTitle }}
        </button>
        <strong v-else aria-live="polite">{{ year }}</strong>
        <button
          type="button"
          class="icon-button"
          :disabled="!canGoForward"
          :aria-label="t(monthView ? 'Next year' : 'Next month')"
          @click="step(1)"
        >
          <AppIcon name="chevron-right" :size="18" />
        </button>
      </div>
      <div class="orbit-calendar-grid" :class="{ 'orbit-calendar-months': monthView }">
        <template v-if="!monthView">
          <span
            v-for="weekday in weekdays"
            :key="weekday"
            class="orbit-calendar-weekday"
            aria-hidden="true"
            >{{ weekday }}</span
          >
          <span v-for="blank in leadingDays" :key="`blank-${blank}`" aria-hidden="true" />
        </template>
        <button
          v-for="item in items"
          :key="item.value"
          type="button"
          class="orbit-calendar-cell"
          :aria-label="item.name"
          :aria-pressed="item.value === model"
          :disabled="item.disabled"
          :tabindex="item.value === active ? 0 : -1"
          :data-calendar-active="item.value === active ? '' : undefined"
          :data-calendar-value="item.value"
          @focus="active = item.value"
          @click="choose(item.value)"
        >
          {{ item.label }}
        </button>
      </div>
    </div>
  </div>
  <input
    v-else
    :value="model"
    :type="mode"
    :class="{ 'month-label': mode === 'month' }"
    :aria-label="label"
    :max="max"
    :disabled="disabled"
    required
    @click="openNative"
    @change="selectNative"
  />
</template>
