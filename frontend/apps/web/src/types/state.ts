/**
 * Jurisdiction type definitions for multi-jurisdiction regulatory document support
 */
import type { JurisdictionCode } from '@deproceduralizer/database/schema';
import { VALID_JURISDICTIONS } from '@deproceduralizer/database/schema';

export type { JurisdictionCode };
export { VALID_JURISDICTIONS };

export interface JurisdictionConfig {
  name: string;
  abbrev: string;
  icon: string;
  accentColor: string;
  bgTint: string;
  regulationsLabel: string;
}

/**
 * Per-jurisdiction display configuration. Each entry drives theming (via CSS
 * variables `--color-state-{code}-*` in tokens.css), navigation labels, and
 * the state selector UI. When adding a jurisdiction, also add matching CSS
 * variables and update `formatStateCitation` in `lib/formatters/citations.ts`.
 */
export const JURISDICTION_CONFIG: Record<JurisdictionCode, JurisdictionConfig> = {
  ny: {
    name: 'New York',
    abbrev: 'NY',
    icon: '🗽',
    accentColor: '#1e40af', // blue-800
    bgTint: 'rgba(30, 64, 175, 0.05)',
    regulationsLabel: 'NY State Regulations',
  },
  nj: {
    name: 'New Jersey',
    abbrev: 'NJ',
    icon: '🏛️',
    accentColor: '#b45309', // amber-700
    bgTint: 'rgba(180, 83, 9, 0.05)',
    regulationsLabel: 'NJ State Regulations',
  },
  nyc: {
    name: 'New York City',
    abbrev: 'NYC',
    icon: '🏙️',
    accentColor: '#059669', // emerald-600
    bgTint: 'rgba(5, 150, 105, 0.05)',
    regulationsLabel: 'NYC Regulations (RCNY)',
  },
  md: {
    name: 'Maryland',
    abbrev: 'MD',
    icon: '🦀',
    accentColor: '#b91c1c', // red-700
    bgTint: 'rgba(185, 28, 28, 0.05)',
    regulationsLabel: 'MD State Regulations (COMAR)',
  },
} as const;

/**
 * Type guard to check if a string is a valid jurisdiction code
 */
export function isValidJurisdiction(jurisdiction: string): jurisdiction is JurisdictionCode {
  return VALID_JURISDICTIONS.some((code) => code === jurisdiction);
}

/**
 * Jurisdictions shown in navigation, selectors, and the home dashboard.
 * Set NEXT_PUBLIC_ENABLED_JURISDICTIONS (comma-separated, e.g. "md") to hide
 * jurisdictions that have no data in this deployment. Defaults to all.
 * Routes for hidden jurisdictions still resolve; they are just not listed.
 */
export const ENABLED_JURISDICTIONS: JurisdictionCode[] = (() => {
  const configured = (process.env.NEXT_PUBLIC_ENABLED_JURISDICTIONS ?? '')
    .split(',')
    .map((code) => code.trim().toLowerCase())
    .filter(isValidJurisdiction);
  return configured.length > 0 ? configured : VALID_JURISDICTIONS;
})();

/**
 * Default jurisdiction when none is selected.
 * Set NEXT_PUBLIC_DEFAULT_JURISDICTION to override; falls back to the first
 * enabled jurisdiction when the configured one is invalid or hidden.
 */
export const DEFAULT_JURISDICTION: JurisdictionCode = (() => {
  const configured = (process.env.NEXT_PUBLIC_DEFAULT_JURISDICTION ?? 'ny').trim().toLowerCase();
  return isValidJurisdiction(configured) && ENABLED_JURISDICTIONS.includes(configured)
    ? configured
    : ENABLED_JURISDICTIONS[0];
})();

/**
 * Get jurisdiction config with fallback to default jurisdiction
 */
export function getJurisdictionConfig(jurisdiction: string): JurisdictionConfig {
  if (isValidJurisdiction(jurisdiction)) {
    return JURISDICTION_CONFIG[jurisdiction];
  }
  return JURISDICTION_CONFIG[DEFAULT_JURISDICTION];
}

/**
 * localStorage key for persisting selected jurisdiction
 */
export const JURISDICTION_STORAGE_KEY = 'selectedState';
