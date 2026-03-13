<script setup lang="ts">
/**
 * KanbanBoard — Tablero principal con columnas por estado, buscador, paginador y modal.
 */
import { onMounted, ref, computed } from 'vue'
import { KANBAN_COLUMNS, LeadStatus } from '../types/lead'
import type { Lead } from '../types/lead'
import { useLeads } from '../composables/useLeads'
import LeadCard from './LeadCard.vue'

const {
  loading,
  extracting,
  error,
  searchQuery,
  currentPage,
  itemsPerPage,
  leadsByStatus,
  totalLeads,
  loadLeads,
  changeStatus,
  triggerExtraction,
  clearLeads,
} = useLeads()

// Modal State
const isModalOpen = ref(false)
const selectedLead = ref<Lead | null>(null)

function openModal(lead: Lead) {
  selectedLead.value = lead
  isModalOpen.value = true
}

function closeModal() {
  isModalOpen.value = false
  selectedLead.value = null
}

// Drag and Drop Logic
function onDragStart(event: DragEvent, lead: Lead) {
  if (event.dataTransfer) {
    event.dataTransfer.effectAllowed = 'move'
    event.dataTransfer.setData('text/plain', lead.id.toString())
  }
}

function onDrop(event: DragEvent, newStatus: LeadStatus) {
  const leadIdStr = event.dataTransfer?.getData('text/plain')
  if (!leadIdStr) return
  const leadId = parseInt(leadIdStr, 10)
  
  // Find lead to avoid unnecessary calls if status is the same
  const lead = leadsByStatus.value[newStatus]?.find(l => l.id === leadId)
  if (!lead && !isNaN(leadId)) {
    changeStatus(leadId, newStatus)
  }
}

const totalPages = computed(() => {
  return Math.ceil(totalLeads.value / itemsPerPage.value) || 1
})

onMounted(() => {
  loadLeads()
})
</script>

<template>
  <div class="min-h-screen bg-slate-50 text-slate-800 font-sans">
    <!-- ── Header ──────────────────────────────────────────────── -->
    <header class="sticky top-0 z-40 backdrop-blur-xl bg-white/90 border-b border-slate-200 shadow-sm">
      <div class="max-w-[1600px] mx-auto px-6 py-4 flex flex-col md:flex-row md:items-center justify-between gap-4">
        
        <!-- Logo & Title -->
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-lg bg-blue-800 flex items-center justify-center text-white font-bold shadow-sm">
            BL
          </div>
          <div>
            <h1 class="text-xl font-bold text-slate-900 tracking-tight">
              Buscador de Licitaciones
            </h1>
            <p class="text-xs text-slate-500">
              Sistema de Detección de Oportunidades
            </p>
          </div>
        </div>

        <!-- Acciones: Buscador y Extraer -->
        <div class="flex items-center gap-3 flex-1 md:max-w-xl justify-end">
          
          <!-- Buscador -->
          <div class="relative w-full max-w-sm flex items-center">
            <span class="absolute left-3 text-slate-400">🔍</span>
            <input 
              v-model="searchQuery"
              @input="currentPage = 1"
              type="text" 
              placeholder="Buscar por título, tecnología, organismo..."
              class="w-full pl-9 pr-10 py-2 bg-white border border-slate-300 rounded-lg text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all shadow-sm"
            >
            <button
              v-if="searchQuery"
              @click="searchQuery = ''; currentPage = 1"
              class="absolute right-2 text-slate-400 hover:text-slate-700 transition-colors flex items-center justify-center w-6 h-6 rounded-full hover:bg-slate-100"
              title="Borrar búsqueda"
            >
              ✕
            </button>
          </div>

          <!-- Botón Extraer Feed -->
          <button
            class="px-5 py-2 rounded-lg font-semibold text-sm transition-all duration-300
                   bg-blue-800 text-white hover:bg-blue-900 hover:shadow-md
                   active:scale-[0.98] disabled:opacity-50 disabled:cursor-not-allowed
                   flex items-center gap-2 whitespace-nowrap shadow-sm"
            :disabled="extracting"
            @click="triggerExtraction"
            title="Extraer nuevas licitaciones del BOE"
          >
            <span
              v-if="extracting"
              class="inline-block w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"
            />
            <span v-else>⬇️</span>
            {{ extracting ? 'Extrayendo…' : 'Extraer Feed' }}
          </button>
        </div>
      </div>
    </header>

    <!-- ── Error Banner ────────────────────────────────────────── -->
    <div
      v-if="error"
      class="max-w-[1600px] mx-auto px-6 mt-4"
    >
      <div class="bg-red-50 border border-red-200 rounded-lg px-4 py-3 
                  text-red-700 text-sm flex items-center justify-between shadow-sm">
        <span>⚠️ {{ error }}</span>
        <button class="text-red-500 hover:text-red-700 font-bold" @click="error = null">✕</button>
      </div>
    </div>

    <!-- ── Loading Skeleton ────────────────────────────────────── -->
    <div
      v-if="loading"
      class="max-w-[1600px] mx-auto px-6 py-12 flex items-center justify-center"
    >
      <div class="flex flex-col items-center gap-4">
        <div class="w-10 h-10 border-4 border-blue-200 border-t-blue-800 rounded-full animate-spin" />
        <p class="text-slate-500 text-sm font-medium">Cargando licitaciones…</p>
      </div>
    </div>

    <!-- ── Kanban Board ────────────────────────────────────────── -->
    <main
      v-else
      class="max-w-[1600px] mx-auto px-6 py-8 flex flex-col min-h-[75vh]"
    >
      <div class="flex-1 grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-6">
        <section
          v-for="column in KANBAN_COLUMNS"
          :key="column.status"
          class="flex flex-col bg-slate-100 rounded-xl p-4 shadow-sm border border-slate-200 transition-colors duration-200 hover:bg-slate-200/50"
          @dragover.prevent
          @dragenter.prevent
          @drop="onDrop($event, column.status)"
        >
          <!-- Column Header -->
          <div
            class="flex items-center gap-2.5 mb-4 pb-3 border-b-2"
            :style="{ borderColor: column.color }"
          >
            <span class="text-lg">{{ column.icon }}</span>
            <h2 class="text-xs font-bold text-slate-700 uppercase tracking-widest">
              {{ column.label }}
            </h2>
            <span
              class="ml-auto px-2.5 py-0.5 rounded-md text-xs font-bold bg-white border border-slate-200 shadow-sm"
              :style="{ color: column.color }"
            >
              {{ leadsByStatus[column.status].length }}
            </span>
          </div>

          <!-- Cards -->
          <div class="flex-1 space-y-3 overflow-y-auto pr-1">
            <TransitionGroup name="card">
              <LeadCard
                v-for="lead in leadsByStatus[column.status]"
                :key="lead.id"
                :lead="lead"
                @change-status="changeStatus"
                @open-modal="openModal"
                @drag-start="onDragStart"
              />
            </TransitionGroup>

            <!-- Empty State -->
            <div
              v-if="leadsByStatus[column.status].length === 0"
              class="flex flex-col items-center justify-center py-10 opacity-60"
            >
              <div class="w-12 h-12 rounded-full bg-slate-200 flex items-center justify-center text-xl mb-2">
                {{ column.icon }}
              </div>
              <p class="text-xs text-slate-500 font-medium">Bandeja vacía</p>
            </div>
          </div>
        </section>
      </div>

      <!-- ── Controles de Paginación ────────────────────────────── -->
      <div class="mt-8 flex items-center justify-between border-t border-slate-200 pt-4">
        <div class="flex items-center gap-2 text-sm text-slate-600">
          <span>Mostrar:</span>
          <select 
            v-model="itemsPerPage" 
            @change="currentPage = 1"
            class="bg-white border border-slate-300 rounded-md px-2 py-1 focus:outline-none focus:ring-2 focus:ring-blue-500 shadow-sm"
          >
            <option :value="10">10</option>
            <option :value="20">20</option>
            <option :value="50">50</option>
            <option :value="100">100</option>
          </select>
          <span>resultados de {{ totalLeads }} totales</span>
        </div>

        <div class="flex items-center gap-2">
          <button 
            class="px-3 py-1 bg-white border border-slate-300 rounded-md text-slate-700 hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed shadow-sm text-sm"
            :disabled="currentPage === 1"
            @click="currentPage--"
          >
            « Anterior
          </button>
          
          <span class="text-sm font-medium text-slate-700 mx-2">
            Página {{ currentPage }} de {{ totalPages }}
          </span>

          <button 
            class="px-3 py-1 bg-white border border-slate-300 rounded-md text-slate-700 hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed shadow-sm text-sm"
            :disabled="currentPage >= totalPages"
            @click="currentPage++"
          >
            Siguiente »
          </button>
        </div>
      </div>

      <!-- Zona Inferior: Botón de Limpiar Data -->
      <div class="mt-6 flex justify-end">
        <button
          class="px-4 py-2 rounded-lg font-semibold text-sm transition-all duration-300
                 bg-white border border-red-200 text-red-600 hover:bg-red-50 hover:border-red-300 hover:shadow-sm
                 active:scale-[0.98] disabled:opacity-50 disabled:cursor-not-allowed
                 flex items-center gap-2 whitespace-nowrap"
          :disabled="loading || extracting || totalLeads === 0"
          @click="clearLeads"
          title="Eliminar todas las licitaciones actuales de forma permanente"
        >
          <span>🗑️</span>
          Vaciar Todos los Registros
        </button>
      </div>
    </main>

    <!-- ── Footer ──────────────────────────────────────────────── -->
    <footer class="bg-slate-100 border-t border-slate-200 py-6 text-center text-sm text-slate-500 mt-auto">
      <div class="max-w-[1600px] mx-auto px-6 flex flex-col md:flex-row items-center justify-center gap-2">
        <span class="font-bold text-slate-700">Tender Search Engine MVP</span>
        <span class="hidden md:inline text-slate-300">|</span>
        <span>© {{ new Date().getFullYear() }} Sunnit Spain IT Demo</span>
      </div>
    </footer>

    <!-- ── Modal Detalle de Licitación (Enterprise Style) ─────── -->
    <Teleport to="body">
      <Transition name="fade">
        <div 
          v-if="isModalOpen && selectedLead" 
          class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm"
          @click.self="closeModal"
        >
          <div class="bg-white rounded-xl shadow-2xl w-full max-w-3xl max-h-[90vh] flex flex-col animate-scale-in overflow-hidden border border-slate-200">
            
            <!-- Modal Header -->
            <div class="px-6 py-4 border-b border-slate-200 flex justify-between items-start bg-slate-50">
              <div class="pr-6">
                <div class="flex gap-2 mb-2">
                  <span class="px-2.5 py-0.5 rounded-full text-[10px] font-bold tracking-wider text-slate-600 border border-slate-300 bg-white">
                    #{{ selectedLead.id }}
                  </span>
                  <span class="px-2.5 py-0.5 rounded-full text-[10px] font-bold tracking-wider bg-blue-100 text-blue-800 border border-blue-200">
                    {{ selectedLead.estado }}
                  </span>
                </div>
                <h2 class="text-xl font-bold text-slate-900 leading-tight">
                  {{ selectedLead.titulo }}
                </h2>
              </div>
              <button 
                @click="closeModal" 
                class="text-slate-400 hover:text-slate-800 bg-slate-200 hover:bg-slate-300 rounded-full w-8 h-8 flex items-center justify-center transition-colors"
                title="Cerrar (Esc)"
              >
                ✕
              </button>
            </div>

            <!-- Modal Body -->
            <div class="p-6 overflow-y-auto flex-1 bg-white space-y-6">
              
              <!-- Info Grid -->
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div class="bg-slate-50 p-4 rounded-lg border border-slate-200">
                  <p class="text-xs uppercase tracking-wider text-slate-500 font-semibold mb-1">Órgano de Contratación</p>
                  <p class="text-sm font-medium text-slate-800">{{ selectedLead.organismo }}</p>
                </div>
                
                <div class="bg-slate-50 p-4 rounded-lg border border-slate-200">
                  <p class="text-xs uppercase tracking-wider text-slate-500 font-semibold mb-1">Presupuesto / Fecha</p>
                  <div class="flex items-center gap-4 text-sm font-medium text-slate-800">
                    <span v-if="selectedLead.presupuesto" class="text-blue-700">
                      💶 {{ new Intl.NumberFormat('es-ES', { style: 'currency', currency: 'EUR', maximumFractionDigits: 0 }).format(selectedLead.presupuesto) }}
                    </span>
                    <span v-else class="text-slate-500">Sin presupuesto indicado</span>
                    <span class="text-slate-400">|</span>
                    <span>📅 {{ new Date(selectedLead.fecha_publicacion).toLocaleDateString('es-ES') }}</span>
                  </div>
                </div>
              </div>

              <!-- Etiquetas -->
              <div v-if="selectedLead.etiquetas.length > 0">
                <p class="text-xs uppercase tracking-wider text-slate-500 font-semibold mb-2">Tecnologías Detectadas</p>
                <div class="flex flex-wrap gap-2">
                  <span 
                    v-for="kw in selectedLead.etiquetas" 
                    :key="kw"
                    class="px-3 py-1 text-xs font-semibold rounded-md bg-slate-800 text-white shadow-sm"
                  >
                    {{ kw }}
                  </span>
                </div>
              </div>

              <!-- Descripción -->
              <div>
                <p class="text-xs uppercase tracking-wider text-slate-500 font-semibold mb-2">Descripción Completa</p>
                <div class="prose prose-sm prose-slate max-w-none text-slate-700 leading-relaxed bg-slate-50 p-4 rounded-lg border border-slate-200 whitespace-pre-wrap">
                  {{ selectedLead.descripcion || 'No se proporcionó descripción detallada en el feed original.' }}
                </div>
              </div>
              
            </div>

            <!-- Modal Footer -->
            <div class="px-6 py-4 border-t border-slate-200 bg-slate-50 flex justify-end gap-3">
              <button 
                @click="closeModal" 
                class="px-4 py-2 text-sm font-medium text-slate-700 bg-white border border-slate-300 rounded-lg hover:bg-slate-100 shadow-sm"
              >
                Cerrar
              </button>
              <a 
                :href="selectedLead.url" 
                target="_blank" 
                rel="noopener noreferrer"
                class="px-5 py-2 text-sm font-bold text-white bg-blue-800 rounded-lg hover:bg-blue-900 shadow-sm flex items-center gap-2"
              >
                Ver Pliego Oficial ↗
              </a>
            </div>

          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<style scoped>
/* TransitionGroup animation */
.card-enter-active {
  transition: all 0.4s ease-out;
}
.card-leave-active {
  transition: all 0.3s ease-in;
}
.card-enter-from {
  opacity: 0;
  transform: translateY(16px) scale(0.95);
}
.card-leave-to {
  opacity: 0;
  transform: translateX(-20px) scale(0.95);
}
.card-move {
  transition: transform 0.4s ease;
}

/* Modal Animations */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.animate-scale-in {
  animation: scaleIn 0.3s ease-out forwards;
}

@keyframes scaleIn {
  0% {
    opacity: 0;
    transform: scale(0.95) translateY(10px);
  }
  100% {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
}
</style>
