<script setup lang="ts">
/**
 * LeadCard — Tarjeta individual de licitación.
 * Muestra título, organismo, fecha, etiquetas y un selector de estado.
 */
import { computed } from 'vue'
import type { Lead } from '../types/lead'
import { KANBAN_COLUMNS, LeadStatus } from '../types/lead'

const props = defineProps<{
  lead: Lead
}>()

const emit = defineEmits<{
  (e: 'changeStatus', id: number, status: LeadStatus): void
  (e: 'openModal', lead: Lead): void
  (e: 'dragStart', event: DragEvent, lead: Lead): void
}>()

const formattedDate = computed(() => {
  try {
    return new Date(props.lead.fecha_publicacion).toLocaleDateString('es-ES', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
    })
  } catch {
    return 'Sin fecha'
  }
})

const formattedBudget = computed(() => {
  if (!props.lead.presupuesto) return null
  return new Intl.NumberFormat('es-ES', {
    style: 'currency',
    currency: 'EUR',
    maximumFractionDigits: 0,
  }).format(props.lead.presupuesto)
})

const availableStatuses = computed(() =>
  KANBAN_COLUMNS.filter((col) => col.status !== props.lead.estado),
)

function onStatusChange(event: Event) {
  const target = event.target as HTMLSelectElement
  emit('changeStatus', props.lead.id, target.value as LeadStatus)
}
</script>

<template>
  <div
    class="group relative bg-white border border-slate-200 rounded-xl p-4 
           transition-all duration-300 hover:border-blue-300 hover:shadow-md 
           hover:-translate-y-0.5 animate-fade-in-up cursor-pointer"
    :data-testid="`lead-card-${lead.id}`"
    draggable="true"
    @dragstart="$emit('dragStart', $event, lead)"
    @click="$emit('openModal', lead)"
  >
    <!-- Header -->
    <div class="flex items-start justify-between gap-2 mb-3">
      <h3 class="text-sm font-semibold text-slate-800 leading-snug line-clamp-2">
        {{ lead.titulo }}
      </h3>
    </div>

    <!-- Organismo -->
    <p class="text-xs text-slate-500 mb-2 line-clamp-1">
      🏢 {{ lead.organismo }}
    </p>

    <!-- Fecha y presupuesto -->
    <div class="flex items-center gap-3 text-xs text-slate-500 mb-3">
      <span>📅 {{ formattedDate }}</span>
      <span v-if="formattedBudget" class="text-slate-700 font-medium">
        💶 {{ formattedBudget }}
      </span>
    </div>

    <!-- Etiquetas -->
    <div v-if="lead.etiquetas.length" class="flex flex-wrap gap-1.5 mb-3">
      <span
        v-for="tag in lead.etiquetas"
        :key="tag"
        class="px-2 py-0.5 text-[10px] font-medium rounded-full 
               bg-blue-50 text-blue-700 border border-blue-200"
      >
        {{ tag }}
      </span>
    </div>

    <!-- Mover a... -->
    <select
      class="w-full mt-1 px-3 py-1.5 text-xs rounded-lg bg-slate-50 border border-slate-200 
             text-slate-600 cursor-pointer transition-colors
             hover:border-blue-300 focus:border-blue-500 focus:outline-none
             appearance-none relative z-10"
      :value="''"
      @click.stop
      @mousedown.stop
      @change="onStatusChange"
    >
      <option value="" disabled selected>Mover a…</option>
      <option
        v-for="col in availableStatuses"
        :key="col.status"
        :value="col.status"
      >
        {{ col.icon }} {{ col.label }}
      </option>
    </select>
  </div>
</template>
