CREATE EXTENSION IF NOT EXISTS btree_gist;
CREATE TYPE stay_date_range AS RANGE (subtype=text, collation="C");
ALTER TABLE allocations ADD CONSTRAINT allocation_no_overlap EXCLUDE USING gist (room_id WITH =, stay_date_range(check_in,check_out,'[)') WITH &&) WHERE (active=1);
