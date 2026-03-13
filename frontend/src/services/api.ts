/**
 * Servicio API REST — llamadas al backend de licitaciones.
 */

import type { Lead, UpdateStatusPayload } from '../types/lead'

const API_BASE = '/api'

class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${url}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })

  if (!response.ok) {
    const errorBody = await response.text()
    throw new ApiError(response.status, errorBody || response.statusText)
  }

  // Handle 204 No Content specifically to avoid empty JSON parsing errors
  if (response.status === 204) {
    return null as unknown as T
  }

  return response.json() as Promise<T>
}

/** Obtiene todas las licitaciones, con filtro opcional por estado. */
export async function fetchLeads(estado?: string): Promise<Lead[]> {
  const query = estado ? `?estado=${estado}` : ''
  return request<Lead[]>(`/leads${query}`)
}

/** Actualiza el estado de una licitación. */
export async function updateLeadStatus(
  id: number,
  payload: UpdateStatusPayload,
): Promise<Lead> {
  return request<Lead>(`/leads/${id}/status`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  })
}

/** Dispara la extracción del feed público. */
export async function extractFeed(): Promise<Lead[]> {
  return request<Lead[]>('/leads/extract', { method: 'POST' })
}

/** Vacía toda la base de datos de licitaciones. */
export async function clearAllLeads(): Promise<void> {
  return request<void>('/leads', { method: 'DELETE' })
}
