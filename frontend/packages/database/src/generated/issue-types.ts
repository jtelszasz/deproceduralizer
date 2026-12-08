// =============================================================================
// Auto-generated from prompts/compliance_issues.yaml
// DO NOT EDIT MANUALLY - Run: python scripts/generate_prompt_types.py
// =============================================================================

/**
 * All compliance issue type identifiers.
 * Source: prompts/compliance_issues.yaml
 */
export const ISSUE_TYPES = [
  "mail_only",
  "certified_mail",
  "fax_required",
  "obsolete_comm",
  "landline",
  "check_payment",
  "cash_only",
  "no_credit_cards",
  "in_person_payment",
  "wet_signature",
  "notarization",
  "witness",
  "embossed_seal",
  "original_document",
  "in_person_submission",
  "in_person_hearing",
  "in_person_pickup",
  "physical_forms",
  "physical_inspection",
  "physical_posting",
  "bulletin_board",
  "obsolete_media",
  "microfiche",
  "obsolete_software",
  "typewriter",
  "pdf_only",
  "carbon_copy",
  "newspaper",
  "multiple_copies",
  "paper_specs",
  "photo_specs",
  "letterhead",
  "handwriting_specs",
  "binding_required",
  "physical_log",
  "routing_slip",
  "storage_location",
  "fixed_window",
  "waiting_period",
  "mandated_reports",
  "reporting_frequency",
  "incorporation_by_reference",
  "fines_fees_penalties",
  "good_moral_character",
  "fee_no_waiver",
  "criminal_history_barrier",
  "english_only",
  "subjective_discretion",
  "disproportionate_fee"
] as const;

/**
 * Type for a valid compliance issue type identifier.
 */
export type IssueType = typeof ISSUE_TYPES[number];

/**
 * Metadata for each issue type.
 */
export interface IssueTypeMeta {
  displayName: string;
  category: string;
  description: string;
  dbIssueType: string;
  updatedAt: string | null;
}

/**
 * Metadata lookup for all issue types.
 * Source: prompts/compliance_issues.yaml
 */
export const ISSUE_TYPE_META: Record<IssueType, IssueTypeMeta> = {
  mail_only: {
    displayName: "Mail-Only Submission",
    category: "Communication",
    description: "Mail required with no electronic alternative",
    dbIssueType: "mail_only",
    updatedAt: "2026-03-05",
  },
  certified_mail: {
    displayName: "Certified/Registered Mail",
    category: "Communication",
    description: "Certified or registered mail required",
    dbIssueType: "certified_mail",
    updatedAt: "2025-12-26",
  },
  fax_required: {
    displayName: "Fax Requirements",
    category: "Communication",
    description: "Fax required or only alternative to mail",
    dbIssueType: "fax_required",
    updatedAt: "2026-03-05",
  },
  obsolete_comm: {
    displayName: "Obsolete Communication",
    category: "Communication",
    description: "Telegram, telex, pager references",
    dbIssueType: "obsolete_comm",
    updatedAt: "2025-12-26",
  },
  landline: {
    displayName: "Landline/Telephone Required",
    category: "Communication",
    description: "Telephone/landline required",
    dbIssueType: "landline",
    updatedAt: "2026-03-05",
  },
  check_payment: {
    displayName: "Check/Money Order Payment",
    category: "Payment",
    description: "Check or money order payment required",
    dbIssueType: "check_payment",
    updatedAt: "2025-12-26",
  },
  cash_only: {
    displayName: "Cash Only Payment",
    category: "Payment",
    description: "Cash-only payment required",
    dbIssueType: "cash_only",
    updatedAt: "2025-12-26",
  },
  no_credit_cards: {
    displayName: "No Credit Cards",
    category: "Payment",
    description: "Credit cards explicitly not accepted",
    dbIssueType: "no_credit_cards",
    updatedAt: "2025-12-26",
  },
  in_person_payment: {
    displayName: "In-Person Payment",
    category: "Payment",
    description: "Payment must be made in person",
    dbIssueType: "in_person_payment",
    updatedAt: "2025-12-26",
  },
  wet_signature: {
    displayName: "Wet Signature",
    category: "Signatures",
    description: "Physical wet/ink signature required",
    dbIssueType: "wet_signature",
    updatedAt: "2025-12-26",
  },
  notarization: {
    displayName: "Notarization Required",
    category: "Signatures",
    description: "Notarization required",
    dbIssueType: "notarization",
    updatedAt: "2026-12-07",
  },
  witness: {
    displayName: "Witness Required",
    category: "Signatures",
    description: "Witness signature required",
    dbIssueType: "witness",
    updatedAt: "2025-12-26",
  },
  embossed_seal: {
    displayName: "Embossed Seal/Stamp",
    category: "Signatures",
    description: "Embossed or official seal required",
    dbIssueType: "embossed_seal",
    updatedAt: "2025-12-26",
  },
  original_document: {
    displayName: "Original Document Required",
    category: "Signatures",
    description: "Original document required (no copies)",
    dbIssueType: "original_document",
    updatedAt: "2025-12-26",
  },
  in_person_submission: {
    displayName: "In-Person Submission",
    category: "Physical Presence",
    description: "Physical presence required for submission",
    dbIssueType: "in_person_submission",
    updatedAt: "2025-12-26",
  },
  in_person_hearing: {
    displayName: "In-Person Hearing/Meeting",
    category: "Physical Presence",
    description: "Physical attendance at hearing required",
    dbIssueType: "in_person_hearing",
    updatedAt: "2025-12-26",
  },
  in_person_pickup: {
    displayName: "In-Person Pickup",
    category: "Physical Presence",
    description: "Must pick up in person",
    dbIssueType: "in_person_pickup",
    updatedAt: "2025-12-26",
  },
  physical_forms: {
    displayName: "Physical Form Retrieval",
    category: "Physical Presence",
    description: "Forms must be obtained from physical location",
    dbIssueType: "physical_forms",
    updatedAt: "2025-12-26",
  },
  physical_inspection: {
    displayName: "Physical Inspection Location",
    category: "Physical Presence",
    description: "Documents available for inspection at location",
    dbIssueType: "physical_inspection",
    updatedAt: "2026-03-05",
  },
  physical_posting: {
    displayName: "Physical Posting Required",
    category: "Physical Presence",
    description: "Signs/notices must be physically posted",
    dbIssueType: "physical_posting",
    updatedAt: "2025-12-26",
  },
  bulletin_board: {
    displayName: "Bulletin Board",
    category: "Physical Presence",
    description: "Bulletin board posting required",
    dbIssueType: "bulletin_board",
    updatedAt: "2025-12-26",
  },
  obsolete_media: {
    displayName: "Obsolete Storage Media",
    category: "Technology",
    description: "Floppy disk, CD-ROM, magnetic tape",
    dbIssueType: "obsolete_media",
    updatedAt: "2025-12-26",
  },
  microfiche: {
    displayName: "Microfiche/Microfilm",
    category: "Technology",
    description: "Microfiche or microfilm references",
    dbIssueType: "microfiche",
    updatedAt: "2025-12-26",
  },
  obsolete_software: {
    displayName: "Obsolete Software/Format",
    category: "Technology",
    description: "WordPerfect, Lotus, DOS references",
    dbIssueType: "obsolete_software",
    updatedAt: "2025-12-26",
  },
  typewriter: {
    displayName: "Typewriter Required",
    category: "Technology",
    description: "Typewriter or typewritten document required",
    dbIssueType: "typewriter",
    updatedAt: "2025-12-26",
  },
  pdf_only: {
    displayName: "PDF Only Format",
    category: "Technology",
    description: "PDF format specifically required",
    dbIssueType: "pdf_only",
    updatedAt: "2025-12-26",
  },
  carbon_copy: {
    displayName: "Carbon/Duplicate Copy",
    category: "Technology",
    description: "Carbon copy or duplicate required",
    dbIssueType: "carbon_copy",
    updatedAt: "2025-12-26",
  },
  newspaper: {
    displayName: "Newspaper Publication",
    category: "Technology",
    description: "Newspaper publication required",
    dbIssueType: "newspaper",
    updatedAt: "2025-12-26",
  },
  multiple_copies: {
    displayName: "Multiple Copy Submission",
    category: "Document Format",
    description: "Multiple physical copies required",
    dbIssueType: "multiple_copies",
    updatedAt: "2025-12-26",
  },
  paper_specs: {
    displayName: "Paper Specifications",
    category: "Document Format",
    description: "Specific paper size/type required",
    dbIssueType: "paper_specs",
    updatedAt: "2025-12-26",
  },
  photo_specs: {
    displayName: "Photo Specifications",
    category: "Document Format",
    description: "Specific photo size/format required",
    dbIssueType: "photo_specs",
    updatedAt: "2025-12-26",
  },
  letterhead: {
    displayName: "Letterhead Required",
    category: "Document Format",
    description: "Official letterhead required",
    dbIssueType: "letterhead",
    updatedAt: "2025-12-26",
  },
  handwriting_specs: {
    displayName: "Handwriting Specifications",
    category: "Document Format",
    description: "Specific handwriting requirements",
    dbIssueType: "handwriting_specs",
    updatedAt: "2025-12-26",
  },
  binding_required: {
    displayName: "Binding Required",
    category: "Document Format",
    description: "Document binding required",
    dbIssueType: "binding_required",
    updatedAt: "2025-12-26",
  },
  physical_log: {
    displayName: "Physical Log/Sign-in",
    category: "Process",
    description: "Physical log book or sign-in sheet required",
    dbIssueType: "physical_log",
    updatedAt: "2025-12-26",
  },
  routing_slip: {
    displayName: "Routing/Transmittal Slip",
    category: "Process",
    description: "Routing or transmittal form required",
    dbIssueType: "routing_slip",
    updatedAt: "2025-12-26",
  },
  storage_location: {
    displayName: "Specific Storage Location",
    category: "Process",
    description: "Records must be kept at specific location",
    dbIssueType: "storage_location",
    updatedAt: "2026-03-05",
  },
  fixed_window: {
    displayName: "Fixed Processing Window",
    category: "Process",
    description: "Applications only during fixed periods",
    dbIssueType: "fixed_window",
    updatedAt: "2025-12-26",
  },
  waiting_period: {
    displayName: "Mandatory Waiting Period",
    category: "Process",
    description: "Mandatory waiting period required",
    dbIssueType: "waiting_period",
    updatedAt: "2025-12-26",
  },
  mandated_reports: {
    displayName: "Mandated Reports",
    category: "Reporting",
    description: "Mandated reporting requirements",
    dbIssueType: "mandated_reports",
    updatedAt: "2026-03-11",
  },
  reporting_frequency: {
    displayName: "Excessive Reporting Frequency",
    category: "Reporting",
    description: "Reporting frequency disproportionate to risk or purpose",
    dbIssueType: "reporting_frequency",
    updatedAt: "2026-03-11",
  },
  incorporation_by_reference: {
    displayName: "Incorporation by Reference",
    category: "External Standards",
    description: "External standards, codes, or documents incorporated by reference",
    dbIssueType: "incorporation_by_reference",
    updatedAt: "2025-12-26",
  },
  fines_fees_penalties: {
    displayName: "Fines, Fees & Penalties",
    category: "Enforcement",
    description: "Monetary charges including fines, fees, penalties, surcharges, and forfeitures",
    dbIssueType: "fines_fees_penalties",
    updatedAt: "2026-12-07",
  },
  good_moral_character: {
    displayName: "Good Moral Character Requirement",
    category: "Equity & Access",
    description: "Vague moral character standard without required balancing test",
    dbIssueType: "good_moral_character",
    updatedAt: "2026-12-07",
  },
  fee_no_waiver: {
    displayName: "Non-Refundable Fee Without Waiver",
    category: "Equity & Access",
    description: "Non-refundable fee with no hardship waiver provision",
    dbIssueType: "fee_no_waiver",
    updatedAt: "2026-03-05",
  },
  criminal_history_barrier: {
    displayName: "Criminal History Barrier",
    category: "Equity & Access",
    description: "Criminal history barrier without required balancing test",
    dbIssueType: "criminal_history_barrier",
    updatedAt: "2026-12-07",
  },
  english_only: {
    displayName: "English-Only Requirement",
    category: "Equity & Access",
    description: "English-only requirement without translation or language access provisions",
    dbIssueType: "english_only",
    updatedAt: "2026-12-07",
  },
  subjective_discretion: {
    displayName: "Unconstrained Discretionary Authority",
    category: "Equity & Access",
    description: "Sole discretion or unconstrained authority without clear standards or appeal",
    dbIssueType: "subjective_discretion",
    updatedAt: "2026-03-11",
  },
  disproportionate_fee: {
    displayName: "Disproportionate Fee",
    category: "Fees & Financial Barriers",
    description: "Fee disproportionate to the regulatory activity or service provided",
    dbIssueType: "disproportionate_fee",
    updatedAt: "2026-03-11",
  }
};

/**
 * Get all issue types in a specific category.
 */
export function getIssueTypesByCategory(category: string): IssueType[] {
  return ISSUE_TYPES.filter(type => ISSUE_TYPE_META[type].category === category);
}

/**
 * Get all unique categories.
 */
export function getCategories(): string[] {
  const categories = new Set(ISSUE_TYPES.map(type => ISSUE_TYPE_META[type].category));
  return Array.from(categories).sort();
}
