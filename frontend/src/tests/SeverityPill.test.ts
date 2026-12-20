import { mount } from '@vue/test-utils';
import { describe, expect, it } from 'vitest';
import SeverityPill from '@/components/SeverityPill.vue';

describe('SeverityPill', () => {
  it('displays CRITICAL for scores >= 70', () => {
    const wrapper = mount(SeverityPill, { props: { score: 82.5 } });
    expect(wrapper.text()).toContain('CRITICAL');
    expect(wrapper.text()).toContain('82.5');
  });

  it('displays MODERATE for scores < 45', () => {
    const wrapper = mount(SeverityPill, { props: { score: 24.0 } });
    expect(wrapper.text()).toContain('MODERATE');
  });
});
