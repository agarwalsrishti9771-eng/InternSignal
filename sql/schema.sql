-- One row per posting, after classification.
DROP TABLE IF EXISTS postings;
CREATE TABLE postings (
    posting_id         TEXT PRIMARY KEY,
    title              TEXT NOT NULL,
    employer           TEXT,
    industry           TEXT,
    location           TEXT,
    work_mode          TEXT,
    date_collected     TEXT,
    source_url         TEXT,
    authorization_text TEXT,
    expected_signal         TEXT,
    is_sample          INTEGER NOT NULL,
    split              TEXT,  -- 'develop' or 'test'
    signal             TEXT NOT NULL CHECK (signal IN ('Green', 'Grey', 'Red')),
    reason             TEXT NOT NULL,
    label              TEXT NOT NULL,
    evidence           TEXT
);
