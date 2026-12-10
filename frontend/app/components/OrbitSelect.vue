<script setup lang="ts" generic="T extends string">
const props = defineProps<{
  options: readonly { value: T; label: string; disabled?: boolean; lang?: string }[]
  id?: string
  label: string
  disabled?: boolean
  required?: boolean
}>()
const model = defineModel<T>({ required: true })
const { t } = useLanguage()
const listId = useId()
const trigger = ref<HTMLButtonElement>()
const picker = ref<HTMLSpanElement>()
const open = ref(false)
const invalid = ref(false)
const activeIndex = ref(-1)
const position = ref<Record<string, string>>({})
const supportsPopover = typeof HTMLElement !== 'undefined' && 'showPopover' in HTMLElement.prototype
const selected = computed(() => props.options.find((option) => option.value === model.value))

function positionPicker(revealSpace = false) {
  const field = trigger.value
  if (!field) return
  const viewport = window.visualViewport
  const viewportBottom = (viewport?.offsetTop ?? 0) + (viewport?.height ?? window.innerHeight)
  let bounds = field.getBoundingClientRect()

  if (revealSpace) {
    const threshold = Number.parseFloat(
      getComputedStyle(field).getPropertyValue('--select-scroll-threshold'),
    )
    if (viewportBottom - bounds.bottom < threshold) {
      field.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' })
      bounds = field.getBoundingClientRect()
    }
  }

  const { bottom, width, left } = bounds
  position.value = {
    top: `${bottom}px`,
    left: `${left}px`,
    width: `${width}px`,
    '--select-available-height': `${Math.max(0, viewportBottom - bottom)}px`,
  }
}

function setActive(index: number) {
  if (index < 0 || props.options[index]?.disabled) return
  activeIndex.value = index
  void nextTick(() => {
    const option = picker.value?.querySelector<HTMLElement>(`[data-option-index="${index}"]`)
    if (!option || !picker.value || !open.value) return
    const item = option.getBoundingClientRect()
    const list = picker.value.getBoundingClientRect()
    if (item.top < list.top) picker.value.scrollTop -= list.top - item.top
    else if (item.bottom > list.bottom) picker.value.scrollTop += item.bottom - list.bottom
  })
}

function show(direction = 1) {
  if (props.disabled || open.value || !picker.value) return
  positionPicker(true)
  picker.value.showPopover()
  open.value = true
  const enabled = props.options
    .map((option, index) => (option.disabled ? -1 : index))
    .filter((i) => i !== -1)
  const index = props.options.findIndex(
    (option) => option.value === model.value && !option.disabled,
  )
  setActive(index >= 0 ? index : ((direction > 0 ? enabled[0] : enabled.at(-1)) ?? -1))
}

function hide() {
  if (picker.value?.matches(':popover-open')) picker.value.hidePopover()
  open.value = false
  activeIndex.value = -1
}

function choose(index: number) {
  const option = props.options[index]
  if (option && !option.disabled) {
    model.value = option.value
    invalid.value = false
    hide()
  }
}

function move(direction: number, from = activeIndex.value) {
  for (
    let index = from + direction;
    index >= 0 && index < props.options.length;
    index += direction
  ) {
    if (!props.options[index]?.disabled) {
      setActive(index)
      return
    }
  }
}

function onKeydown(event: KeyboardEvent) {
  const key = event.key
  if (key === 'Tab') {
    if (open.value) hide()
    return
  }
  if (key === 'Escape') {
    if (open.value) {
      event.preventDefault()
      event.stopPropagation()
      hide()
    }
    return
  }
  if (key === 'ArrowDown' || key === 'ArrowUp') {
    event.preventDefault()
    const direction = key === 'ArrowDown' ? 1 : -1
    if (open.value) move(direction)
    else show(direction)
  } else if (key === 'Enter' || key === ' ') {
    event.preventDefault()
    if (open.value) choose(activeIndex.value)
    else show()
  } else if (open.value && (key === 'Home' || key === 'End')) {
    event.preventDefault()
    if (key === 'Home') move(1, -1)
    else move(-1, props.options.length)
  } else if (key.length === 1 && !event.ctrlKey && !event.metaKey && !event.altKey) {
    if (!open.value) show()
    const index = props.options.findIndex(
      (option) =>
        !option.disabled && option.label.toLocaleLowerCase().startsWith(key.toLocaleLowerCase()),
    )
    if (index >= 0) setActive(index)
  }
}

function onToggle() {
  if (!picker.value?.matches(':popover-open')) {
    open.value = false
    activeIndex.value = -1
  }
}

function onInvalid() {
  invalid.value = true
  trigger.value?.focus()
}

function onOutsidePress(event: PointerEvent) {
  const target = event.target
  if (
    open.value &&
    target instanceof Node &&
    !trigger.value?.contains(target) &&
    !picker.value?.contains(target)
  )
    hide()
}

watch(
  () => props.disabled,
  (disabled) => {
    if (disabled) hide()
  },
)
watch(model, () => {
  invalid.value = false
})
function onViewportChange(event: Event) {
  if (open.value && event.target !== picker.value) positionPicker()
}
onMounted(() => {
  window.addEventListener('scroll', onViewportChange, true)
  window.addEventListener('resize', onViewportChange)
  window.visualViewport?.addEventListener('resize', onViewportChange)
  document.addEventListener('pointerdown', onOutsidePress, true)
})
onBeforeUnmount(() => {
  window.removeEventListener('scroll', onViewportChange, true)
  window.removeEventListener('resize', onViewportChange)
  window.visualViewport?.removeEventListener('resize', onViewportChange)
  document.removeEventListener('pointerdown', onOutsidePress, true)
})
</script>

<template>
  <span v-if="supportsPopover" class="orbit-select">
    <button
      :id="id"
      ref="trigger"
      type="button"
      class="orbit-select-trigger"
      role="combobox"
      :aria-label="label"
      :aria-expanded="open"
      :aria-controls="listId"
      :aria-required="required || undefined"
      :aria-invalid="invalid || undefined"
      :aria-activedescendant="open && activeIndex >= 0 ? `${listId}-${activeIndex}` : undefined"
      :disabled="disabled"
      @click="open ? hide() : show()"
      @keydown="onKeydown"
      @blur="hide()"
    >
      <span :lang="selected?.lang">{{ selected?.label ?? t('Choose an option.') }}</span>
      <span class="orbit-select-chevron" aria-hidden="true" />
    </button>
    <select
      class="orbit-select-validation"
      :value="model"
      :required="required"
      :disabled="disabled"
      tabindex="-1"
      aria-hidden="true"
      @invalid.prevent="onInvalid"
    >
      <option
        v-for="option in options"
        :key="option.value"
        :value="option.value"
        :disabled="option.disabled"
      >
        {{ option.label }}
      </option>
    </select>
    <span v-if="invalid" class="form-error" role="alert">{{ t('Choose an option.') }}</span>
    <span
      :id="listId"
      ref="picker"
      class="orbit-select-picker"
      popover="manual"
      role="listbox"
      :aria-label="label"
      :style="position"
      @toggle="onToggle"
    >
      <span
        v-for="(option, index) in options"
        :id="`${listId}-${index}`"
        :key="option.value"
        :data-option-index="index"
        role="option"
        class="orbit-select-option"
        :class="{ 'is-active': activeIndex === index }"
        :aria-selected="option.value === model"
        :aria-disabled="option.disabled || undefined"
        :lang="option.lang"
        @mousedown.prevent
        @click.stop.prevent="choose(index)"
      >
        {{ option.label }}
        <AppIcon v-if="option.value === model && !option.disabled" name="check" :size="16" />
      </span>
    </span>
  </span>
  <select
    v-else
    :id="id"
    v-model="model"
    :aria-label="label"
    :disabled="disabled"
    :required="required"
  >
    <option
      v-for="option in options"
      :key="option.value"
      :value="option.value"
      :disabled="option.disabled"
      :lang="option.lang"
    >
      {{ option.label }}
    </option>
  </select>
</template>
