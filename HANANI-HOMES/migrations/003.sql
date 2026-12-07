ALTER TABLE properties ADD COLUMN rental_type TEXT NOT NULL DEFAULT 'ROOM' CHECK(rental_type IN ('ROOM','ENTIRE_HOME'));
ALTER TABLE properties ADD COLUMN gallery TEXT NOT NULL DEFAULT '[]';
ALTER TABLE room_types ADD COLUMN room_size TEXT NOT NULL DEFAULT 'SMALL' CHECK(room_size IN ('SMALL','LARGE','ENTIRE'));
ALTER TABLE booking_rooms ADD COLUMN adults INTEGER CHECK(adults>=0);
ALTER TABLE booking_rooms ADD COLUMN children INTEGER CHECK(children>=0);
UPDATE room_types SET room_size='LARGE' WHERE capacity>2;
