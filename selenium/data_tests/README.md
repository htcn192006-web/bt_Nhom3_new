# Synthetic test accounts

The Laravel `Database\Seeders\SeleniumTestSeeder` creates three synthetic students and one synthetic non-student account used to verify role access. Their usernames and `.test` emails are fixed fictional identifiers; passwords are read from the local Laravel `.env` and supplied to the browser through `selenium/.env`.

Do not add account/password JSON files, real student records, or copied environment files here. Reset request history by rerunning the guarded seeder against the dedicated Selenium database; it clears certificate requests only for these three synthetic student fixtures.
