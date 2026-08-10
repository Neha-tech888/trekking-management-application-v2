# Database Models and Schema Setup

Implemented a unified `User` model for Admin, Trek Staff and Trekker roles, plus `StaffProfile`, `Trek`, `Booking`, `Notification` and `ExportJob` tables. Relationships connect users to bookings, staff to assigned treks, and treks to bookings. The Admin is created programmatically by `seed.py`. Passwords are stored as hashes, and a unique user/trek booking constraint prevents duplicate booking records.
