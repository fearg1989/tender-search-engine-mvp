/**
 * Tipos compartidos del dominio — Lead de licitación pública.
 */

export enum LeadStatus {
  PENDIENTE = 'PENDIENTE',
  CONTACTADO = 'CONTACTADO',
  RECHAZADO = 'RECHAZADO',
  CERRADO = 'CERRADO',
}

export interface Lead {
  id: number
  titulo: string
  descripcion: string
  organismo: string
  presupuesto: number | null
  fecha_publicacion: string
  url: string
  estado: LeadStatus
  etiquetas: string[]
}

export interface UpdateStatusPayload {
  estado: LeadStatus
}

/** Metadatos de cada columna del Kanban */
export interface KanbanColumn {
  status: LeadStatus
  label: string
  color: string
  icon: string
}

export const KANBAN_COLUMNS: KanbanColumn[] = [
  { status: LeadStatus.PENDIENTE, label: 'Pendiente', color: 'var(--color-pendiente)', icon: '📋' },
  { status: LeadStatus.CONTACTADO, label: 'Contactado', color: 'var(--color-contactado)', icon: '📞' },
  { status: LeadStatus.RECHAZADO, label: 'Rechazado', color: 'var(--color-rechazado)', icon: '❌' },
  { status: LeadStatus.CERRADO, label: 'Cerrado', color: 'var(--color-cerrado)', icon: '✅' },
]
