-- Add Maryland (COMAR, Code of Maryland Regulations) as a jurisdiction.
-- Adds comar_* hierarchy columns and allows 'MD' in every jurisdiction CHECK constraint.
--
-- COMAR hierarchy: Title > [Part, Title 26 only] > Subtitle > Chapter > Regulation
-- (e.g. COMAR 09.12.51.06). Regulations are stored at hierarchy_level = 'section'
-- in comar_section, matching nycrr_section / njac_section / rcny_section.

BEGIN;

-- Step 1: COMAR hierarchy columns
ALTER TABLE regulatory_documents
    ADD COLUMN IF NOT EXISTS comar_title varchar(20),
    ADD COLUMN IF NOT EXISTS comar_title_name text,
    ADD COLUMN IF NOT EXISTS comar_part varchar(20),
    ADD COLUMN IF NOT EXISTS comar_part_name text,
    ADD COLUMN IF NOT EXISTS comar_subtitle varchar(20),
    ADD COLUMN IF NOT EXISTS comar_subtitle_name text,
    ADD COLUMN IF NOT EXISTS comar_chapter varchar(20),
    ADD COLUMN IF NOT EXISTS comar_chapter_name text,
    ADD COLUMN IF NOT EXISTS comar_section varchar(50),
    ADD COLUMN IF NOT EXISTS comar_section_name text;

CREATE INDEX IF NOT EXISTS idx_rd_comar_title ON regulatory_documents(comar_title) WHERE jurisdiction = 'MD';

-- Step 2: Allow 'MD' in every CHECK constraint that lists the jurisdiction codes.
-- Rewrites each constraint that contains 'NYC' but not yet 'MD' (idempotent), so
-- tables added since the NYC migrations (0045-0047) are covered without naming them.
DO $$
DECLARE
    con record;
    new_def text;
BEGIN
    FOR con IN
        SELECT c.conname, c.conrelid::regclass AS tbl, pg_get_constraintdef(c.oid) AS def
        FROM pg_constraint c
        JOIN pg_namespace n ON n.oid = c.connamespace
        WHERE n.nspname = 'public'
          AND c.contype = 'c'
          AND pg_get_constraintdef(c.oid) LIKE '%''NYC''::character varying%'
          AND pg_get_constraintdef(c.oid) NOT LIKE '%''MD''::character varying%'
    LOOP
        new_def := replace(
            con.def,
            '(''NYC''::character varying)::text',
            '(''NYC''::character varying)::text, (''MD''::character varying)::text'
        );
        IF new_def = con.def THEN
            RAISE EXCEPTION 'Unexpected constraint format for %.%: %', con.tbl, con.conname, con.def;
        END IF;
        EXECUTE format('ALTER TABLE %s DROP CONSTRAINT %I', con.tbl, con.conname);
        EXECUTE format('ALTER TABLE %s ADD CONSTRAINT %I %s', con.tbl, con.conname, new_def);
    END LOOP;
END $$;

COMMIT;
