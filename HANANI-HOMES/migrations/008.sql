ALTER TABLE bookings ADD COLUMN promo_code TEXT;
ALTER TABLE bookings ADD COLUMN promo_code_source TEXT;
UPDATE bookings SET promo_code=(SELECT p.code FROM redemptions r JOIN promotions p ON p.id=r.promotion_id WHERE r.booking_id=bookings.id),promo_code_source='LEGACY_REFERENCE' WHERE EXISTS(SELECT 1 FROM redemptions r WHERE r.booking_id=bookings.id);
