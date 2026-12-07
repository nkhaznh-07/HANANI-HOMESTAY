ALTER TABLE audit ADD COLUMN actor_name TEXT;
ALTER TABLE audit ADD COLUMN actor_role TEXT;
ALTER TABLE audit ADD COLUMN actor_scope TEXT;
ALTER TABLE audit ADD COLUMN booking_id TEXT;
CREATE INDEX IF NOT EXISTS ix_audit_booking ON audit(booking_id,created_at);
CREATE INDEX IF NOT EXISTS ix_audit_scope ON audit(property_id,created_at);
CREATE INDEX IF NOT EXISTS ix_audit_entity ON audit(entity_id,action,created_at);
ALTER TABLE payments ADD COLUMN channel_detail TEXT;
ALTER TABLE payments ADD COLUMN external_reference TEXT;
