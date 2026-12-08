/**
 * Format COMAR (Code of Maryland Regulations) citation
 * Example output: "COMAR 09.12.51.06", "COMAR 09.12.51", or "COMAR Title 09"
 */
export function formatComarCitation(
  comarTitle: string | null,
  comarChapter: string | null,
  comarSection: string | null
): string | null {
  if (comarSection) {
    return `COMAR ${comarSection}`;
  }

  if (comarChapter) {
    return `COMAR ${comarChapter}`;
  }

  if (comarTitle) {
    return `COMAR Title ${comarTitle}`;
  }

  return null;
}
