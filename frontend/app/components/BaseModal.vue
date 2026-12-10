<script setup lang="ts">
import { onMounted, ref, useId } from 'vue'

const { t } = useLanguage()

defineProps<{ title: string; busy?: boolean }>()
const emit = defineEmits<{ close: [] }>()
const dialog = ref<HTMLDialogElement>()
const titleId = useId()

// O elemento nativo gerencia Escape e mantém o foco dentro da janela modal.
onMounted(() => {
  dialog.value?.showModal()
})

function closeOnBackdrop(event: MouseEvent) {
  if (event.target !== dialog.value) return
  const bounds = dialog.value.getBoundingClientRect()
  if (
    event.clientX < bounds.left ||
    event.clientX > bounds.right ||
    event.clientY < bounds.top ||
    event.clientY > bounds.bottom
  )
    emit('close')
}
</script>

<template>
  <dialog
    ref="dialog"
    class="modal"
    :aria-labelledby="titleId"
    @cancel.prevent="emit('close')"
    @click="closeOnBackdrop"
  >
    <header class="modal-heading">
      <h2 :id="titleId">{{ title }}</h2>
      <button
        class="icon-button"
        :aria-label="t('Close dialog')"
        :disabled="busy"
        @click="emit('close')"
      >
        <AppIcon name="close" />
      </button>
    </header>
    <slot />
  </dialog>
</template>
