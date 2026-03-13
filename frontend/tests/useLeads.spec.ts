/**
 * Test unitario del composable useLeads.
 * Mockea la capa de servicio API para aislar la lógica de estado.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest'
import { nextTick } from 'vue'
import { useLeads } from '../src/composables/useLeads'
import { LeadStatus } from '../src/types/lead'
import type { Lead } from '../src/types/lead'

// Mock del módulo de servicios API
vi.mock('../src/services/api', () => ({
  fetchLeads: vi.fn(),
  updateLeadStatus: vi.fn(),
  extractFeed: vi.fn(),
}))

import { fetchLeads, updateLeadStatus, extractFeed } from '../src/services/api'

const mockLeads: Lead[] = [
  {
    id: 1,
    titulo: 'Desarrollo de software para la nube',
    organismo: 'Ayuntamiento de Madrid',
    presupuesto: 150000,
    fecha_publicacion: '2026-01-15T00:00:00',
    url: 'https://example.com/1',
    estado: LeadStatus.PENDIENTE,
    etiquetas: ['software', 'nube'],
  },
  {
    id: 2,
    titulo: 'Migración AWS del sistema de datos',
    organismo: 'Ministerio de Hacienda',
    presupuesto: 500000,
    fecha_publicacion: '2026-02-10T00:00:00',
    url: 'https://example.com/2',
    estado: LeadStatus.CONTACTADO,
    etiquetas: ['aws', 'datos', 'migración'],
  },
]

describe('useLeads', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('loadLeads obtiene y almacena los leads correctamente', async () => {
    vi.mocked(fetchLeads).mockResolvedValue(mockLeads)

    const { leads, loading, loadLeads } = useLeads()

    expect(leads.value).toHaveLength(0)
    expect(loading.value).toBe(false)

    const promise = loadLeads()
    expect(loading.value).toBe(true)

    await promise
    expect(loading.value).toBe(false)
    expect(leads.value).toHaveLength(2)
    expect(leads.value[0].titulo).toBe('Desarrollo de software para la nube')
  })

  it('leadsByStatus agrupa correctamente por estado', async () => {
    vi.mocked(fetchLeads).mockResolvedValue(mockLeads)

    const { leadsByStatus, loadLeads } = useLeads()
    await loadLeads()

    expect(leadsByStatus.value[LeadStatus.PENDIENTE]).toHaveLength(1)
    expect(leadsByStatus.value[LeadStatus.CONTACTADO]).toHaveLength(1)
    expect(leadsByStatus.value[LeadStatus.RECHAZADO]).toHaveLength(0)
    expect(leadsByStatus.value[LeadStatus.CERRADO]).toHaveLength(0)
  })

  it('changeStatus actualiza el estado de forma optimista', async () => {
    vi.mocked(fetchLeads).mockResolvedValue([mockLeads[0]])
    vi.mocked(updateLeadStatus).mockResolvedValue({
      ...mockLeads[0],
      estado: LeadStatus.CONTACTADO,
    })

    const { leads, loadLeads, changeStatus } = useLeads()
    await loadLeads()

    // Actualización optimista: el estado cambia inmediatamente
    const promise = changeStatus(1, LeadStatus.CONTACTADO)
    expect(leads.value[0].estado).toBe(LeadStatus.CONTACTADO)

    await promise
    expect(updateLeadStatus).toHaveBeenCalledWith(1, {
      estado: LeadStatus.CONTACTADO,
    })
  })

  it('changeStatus hace rollback si la API falla', async () => {
    vi.mocked(fetchLeads).mockResolvedValue([mockLeads[0]])
    vi.mocked(updateLeadStatus).mockRejectedValue(new Error('Network error'))

    const { leads, error, loadLeads, changeStatus } = useLeads()
    await loadLeads()

    await changeStatus(1, LeadStatus.RECHAZADO)

    // Rollback al estado original
    expect(leads.value[0].estado).toBe(LeadStatus.PENDIENTE)
    expect(error.value).toBe('Network error')
  })

  it('triggerExtraction extrae el feed y recarga los leads', async () => {
    vi.mocked(extractFeed).mockResolvedValue(mockLeads)
    vi.mocked(fetchLeads).mockResolvedValue(mockLeads)

    const { extracting, triggerExtraction } = useLeads()

    const promise = triggerExtraction()
    expect(extracting.value).toBe(true)

    await promise
    expect(extracting.value).toBe(false)
    expect(extractFeed).toHaveBeenCalled()
    expect(fetchLeads).toHaveBeenCalled()
  })

  it('loadLeads maneja errores de la API correctamente', async () => {
    vi.mocked(fetchLeads).mockRejectedValue(new Error('Server error'))

    const { error, loadLeads } = useLeads()
    await loadLeads()

    expect(error.value).toBe('Server error')
  })
})
