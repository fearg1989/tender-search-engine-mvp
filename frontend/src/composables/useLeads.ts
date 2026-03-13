/**
 * Composable: useLeads
 *
 * Gestiona el estado reactivo de los leads de licitaciones.
 * Separa la lógica de negocio y acceso a datos de los componentes de vista.
 */

import { computed, ref } from 'vue'
import type { Lead } from '../types/lead'
import { LeadStatus } from '../types/lead'
import { clearAllLeads, extractFeed, fetchLeads, updateLeadStatus } from '../services/api'

export function useLeads() {
  const leads = ref<Lead[]>([])
  const loading = ref(false)
  const extracting = ref(false)
  const error = ref<string | null>(null)

  // Reactive state for search and pagination
  const searchQuery = ref('')
  const currentPage = ref(1)
  const itemsPerPage = ref(10)

  /** Filtra los leads según la búsqueda */
  const filteredLeads = computed(() => {
    if (!searchQuery.value) return leads.value
    const q = searchQuery.value.toLowerCase()
    return leads.value.filter(
      (lead) =>
        lead.titulo.toLowerCase().includes(q) ||
        (lead.descripcion && lead.descripcion.toLowerCase().includes(q))
    )
  })

  /** Pagina los leads filtrados */
  const paginatedLeads = computed(() => {
    const start = (currentPage.value - 1) * itemsPerPage.value
    const end = start + itemsPerPage.value
    return filteredLeads.value.slice(start, end)
  })

  /** Agrupa leads paginados por estado para las columnas del Kanban. */
  const leadsByStatus = computed(() => {
    const grouped: Record<LeadStatus, Lead[]> = {
      [LeadStatus.PENDIENTE]: [],
      [LeadStatus.CONTACTADO]: [],
      [LeadStatus.RECHAZADO]: [],
      [LeadStatus.CERRADO]: [],
    }
    for (const lead of paginatedLeads.value) {
      const bucket = grouped[lead.estado]
      if (bucket) {
        bucket.push(lead)
      }
    }
    return grouped
  })

  /** Cuenta total de filtrados (no solo de la página). */
  const totalLeads = computed(() => filteredLeads.value.length)

  /** Carga todos los leads desde la API. */
  async function loadLeads(): Promise<void> {
    loading.value = true
    error.value = null
    try {
      leads.value = await fetchLeads()
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Error al cargar los leads'
    } finally {
      loading.value = false
    }
  }

  /** Cambia el estado de un lead y actualiza la vista de forma optimista. */
  async function changeStatus(id: number, newStatus: LeadStatus): Promise<void> {
    // Actualización optimista
    const previousLeads = [...leads.value]
    leads.value = leads.value.map((l) =>
      l.id === id ? { ...l, estado: newStatus } : l,
    )

    try {
      await updateLeadStatus(id, { estado: newStatus })
    } catch (err) {
      // Rollback en caso de error
      leads.value = previousLeads
      error.value = err instanceof Error ? err.message : 'Error al actualizar estado'
    }
  }

  /** Dispara la extracción del feed y recarga los leads. */
  async function triggerExtraction(): Promise<void> {
    extracting.value = true
    error.value = null
    try {
      await extractFeed()
      await loadLeads()
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Error al extraer el feed'
    } finally {
      extracting.value = false
    }
  }

  /** Vacía todas las licitaciones de la base de datos y la vista. */
  async function clearLeads(): Promise<void> {
    loading.value = true
    error.value = null
    try {
      await clearAllLeads()
      leads.value = []
      currentPage.value = 1
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Error al vaciar los datos'
    } finally {
      loading.value = false
    }
  }

  return {
    leads,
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
  }
}
