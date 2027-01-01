<?php

namespace Database\Seeders;

use App\Models\CertificateRequest;
use App\Models\Student;
use App\Models\User;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\DB;
use RuntimeException;

class SeleniumTestSeeder extends Seeder
{
    public function run(): void
    {
        $database = DB::connection()->getDatabaseName();
        if (
            app()->environment('production')
            || ! in_array($database, ['software_testing_lab_selenium', 'software_testing_lab_selenium_test'], true)
        ) {
            throw new RuntimeException(
                'Selenium fixtures are restricted to software_testing_lab_selenium[_test], outside production.',
            );
        }

        $passwords = [
            'qa-student-001' => config('selenium.test_password'),
            'qa-student-002' => config('selenium.second_test_password'),
        ];
        foreach ($passwords as $username => $password) {
            if (! is_string($password) || trim($password) === '') {
                throw new RuntimeException("Set a local-only password for {$username} before seeding.");
            }
        }

        DB::transaction(function () use ($passwords): void {
            $students = [];
            foreach ([
                ['qa-student-001', 'QA-SV-001', 'Selenium Student One'],
                ['qa-student-002', 'QA-SV-002', 'Selenium Student Two'],
            ] as [$username, $studentCode, $name]) {
                $email = $username.'@selenium.test';
                $user = User::query()->updateOrCreate(
                    ['username' => $username],
                    [
                        'name' => $name,
                        'email' => $email,
                        'password' => $passwords[$username],
                        'role' => 'student',
                        'status' => 'active',
                        'failed_login_count' => 0,
                        'locked_until' => null,
                    ],
                );
                $student = Student::query()->updateOrCreate(
                    ['student_code' => $studentCode],
                    [
                        'user_id' => $user->id,
                        'full_name' => $name,
                        'dob' => null,
                        'department' => 'QA Test Department',
                        'cohort' => 'QA-TEST',
                        'email' => $email,
                        'phone' => null,
                        'address' => null,
                        'credit_balance' => 0,
                    ],
                );
                $students[$username] = $student;
            }

            $studentIds = array_map(static fn (Student $student): int => $student->id, $students);
            CertificateRequest::query()->whereIn('student_id', $studentIds)->delete();

            CertificateRequest::query()->create([
                'request_code' => 'SELENIUM-PENDING-001',
                'student_id' => $students['qa-student-001']->id,
                'certificate_type' => 'enrollment',
                'purpose' => 'personal_file',
                'other_purpose' => null,
                'quantity' => 1,
                'contact_email' => 'qa-student-001@selenium.test',
                'delivery_method' => 'email',
                'status' => 'pending',
                'cancelled_at' => null,
                'created_at' => now()->subDay(),
            ]);

            CertificateRequest::query()->create([
                'request_code' => 'SELENIUM-COMPLETED-001',
                'student_id' => $students['qa-student-001']->id,
                'certificate_type' => 'transcript',
                'purpose' => 'employment',
                'other_purpose' => null,
                'quantity' => 1,
                'contact_email' => 'qa-student-001@selenium.test',
                'delivery_method' => 'office',
                'status' => 'completed',
                'cancelled_at' => null,
                'created_at' => now()->subDays(2),
            ]);
        });

        $this->command?->info('Created two synthetic Selenium student accounts and reset their certificate test history.');
    }
}
