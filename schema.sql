CREATE TABLE seats (
    seat TEXT PRIMARY KEY NOT NULL
);

CREATE TABLE bookings (
    session_id TEXT NOT NULL,
    seat TEXT NOT NULL REFERENCES seats(seat),
    student TEXT NOT NULL CHECK (length(trim(student)) > 0),
    PRIMARY KEY (session_id, seat),
    UNIQUE (session_id, student)
);
