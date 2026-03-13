/**
 * Test de componente para LeadCard.
 * Verifica el renderizado correcto de los datos del lead.
 */

import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import LeadCard from '../src/components/LeadCard.vue'
import { LeadStatus } from '../src/types/lead'
import type { Lead } from '../src/types/lead'

const sampleLead: Lead = {
  id: 42,
  titulo: 'Desarrollo de plataforma cloud para gestión de datos',
  descripcion: 'Se requiere una plataforma innovadora para la gestión y análisis de datos en la nube...',
  organismo: 'Ministerio de Transformación Digital',
  presupuesto: 250000,
  fecha_publicacion: '2026-03-01T10:00:00',
  url: 'https://contratacion.example.com/42',
  estado: LeadStatus.PENDIENTE,
  etiquetas: ['cloud', 'datos', 'plataforma'],
}

describe('LeadCard', () => {
  it('renderiza el título del lead', () => {
    const wrapper = mount(LeadCard, {
      props: { lead: sampleLead },
    })

    expect(wrapper.text()).toContain(sampleLead.titulo)
  })

  it('renderiza el organismo', () => {
    const wrapper = mount(LeadCard, {
      props: { lead: sampleLead },
    })

    expect(wrapper.text()).toContain(sampleLead.organismo)
  })

  it('renderiza las etiquetas', () => {
    const wrapper = mount(LeadCard, {
      props: { lead: sampleLead },
    })

    for (const tag of sampleLead.etiquetas) {
      expect(wrapper.text()).toContain(tag)
    }
  })

  it('renderiza el presupuesto formateado', () => {
    const wrapper = mount(LeadCard, {
      props: { lead: sampleLead },
    })

    // El presupuesto se formatea como moneda española
    expect(wrapper.text()).toContain('250.000')
  })

  it('emite openModal al hacer clic en la tarjeta', async () => {
    const wrapper = mount(LeadCard, {
      props: { lead: sampleLead },
    })

    await wrapper.trigger('click')
    expect(wrapper.emitted('openModal')).toBeTruthy()
    expect(wrapper.emitted('openModal')![0]).toEqual([sampleLead])
  })

  it('muestra opciones de cambio de estado (excluye el estado actual)', () => {
    const wrapper = mount(LeadCard, {
      props: { lead: sampleLead },
    })

    const options = wrapper.findAll('option')
    // 1 (disabled placeholder) + 3 (otros estados)
    expect(options).toHaveLength(4)
    // No debe incluir el estado actual (PENDIENTE)
    const optionValues = options.map((o) => o.attributes('value')).filter(Boolean)
    expect(optionValues).not.toContain(LeadStatus.PENDIENTE)
  })

  it('emite changeStatus al seleccionar un nuevo estado', async () => {
    const wrapper = mount(LeadCard, {
      props: { lead: sampleLead },
    })

    const select = wrapper.find('select')
    await select.setValue(LeadStatus.CONTACTADO)

    expect(wrapper.emitted('changeStatus')).toBeTruthy()
    expect(wrapper.emitted('changeStatus')![0]).toEqual([
      sampleLead.id,
      LeadStatus.CONTACTADO,
    ])
  })

  it('no muestra presupuesto si es null', () => {
    const leadSinPresupuesto: Lead = { ...sampleLead, presupuesto: null }
    const wrapper = mount(LeadCard, {
      props: { lead: leadSinPresupuesto },
    })

    expect(wrapper.text()).not.toContain('💶')
  })

  it('tiene el data-testid correcto', () => {
    const wrapper = mount(LeadCard, {
      props: { lead: sampleLead },
    })

    expect(wrapper.find('[data-testid="lead-card-42"]').exists()).toBe(true)
  })
})
