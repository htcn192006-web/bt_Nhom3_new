<?php

namespace Tests\Feature;

use App\Models\Student;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Hash;
use Tests\TestCase;

class ProfileRulesTest extends TestCase
{
    use RefreshDatabase;

    private User $userA;
    private Student $studentA;
    private User $userB;
    private Student $studentB;

    protected function setUp(): void
    {
        parent::setUp();

        $emailA = '030240240190@stl.test';
        $emailB = '030240240187@stl.test';

        $this->userA = User::create([
            'name' => 'Sinh viên A',
            'username' => '030240240190',
            'email' => $emailA,
            'password' => Hash::make('password123'),
            'role' => 'student',
            'status' => 'active',
        ]);

        $this->studentA = Student::create([
            'user_id' => $this->userA->id,
            'student_code' => '030240240190',
            'full_name' => 'Sinh viên A',
            'department' => 'Công nghệ thông tin',
            'cohort' => 'K38',
            'email' => $emailA,
            'phone' => '0912345678',
            'address' => 'Địa chỉ cũ',
            'preferred_contact_method' => 'email',
            'emergency_contact_name' => null,
            'emergency_contact_phone' => null,
            'credit_balance' => 0,
        ]);

        $this->userB = User::create([
            'name' => 'Sinh viên B',
            'username' => '030240240187',
            'email' => $emailB,
            'password' => Hash::make('password123'),
            'role' => 'student',
            'status' => 'active',
        ]);

        $this->studentB = Student::create([
            'user_id' => $this->userB->id,
            'student_code' => '030240240187',
            'full_name' => 'Sinh viên B',
            'department' => 'Công nghệ thông tin',
            'cohort' => 'K38',
            'email' => $emailB,
            'phone' => '0987654321',
            'address' => 'Địa chỉ SV B',
            'preferred_contact_method' => 'email',
            'credit_balance' => 0,
        ]);
    }

    private function validEmailOfLength(int $length, string $suffix = '.stl.test'): string
    {
        $local = '030240240190';
        $at = '@';
        $domainBodyLen = $length - strlen($local) - strlen($at) - strlen($suffix);

        $labels = [];
        $remaining = $domainBodyLen;
        $idx = 1;
        while ($remaining > 0) {
            $chunk = min(63, $remaining);
            $prefix = "s{$idx}-";
            $labels[] = substr($prefix . str_repeat('a', $chunk), 0, $chunk);
            $remaining -= ($chunk + 1);
            $idx++;
        }

        $email = $local . $at . implode('.', $labels) . $suffix;
        $this->assertSame($length, strlen($email));

        return $email;
    }

    /** TC_1 (PF04): Biên độ dài email 254 (pass) và 255 (fail) */
    public function test_tc_11_email_length_boundary_254_and_255(): void
{
    // (a) Đúng chuẩn mssv@stl.test (hợp lệ, <= 254 ký tự) -> lưu/giữ hợp lệ, không lỗi
    $this->actingAs($this->userA)
        ->patch(route('profile.update'), [
            'email' => '030240240190@stl.test',
            'phone' => '0912345678',
            'preferred_contact_method' => 'email',
        ])
        ->assertSessionHasNoErrors();

    $this->assertSame('030240240190@stl.test', $this->studentA->fresh()->email);

    // (b) Vượt biên / sai chuẩn (255 ký tự) -> từ chối, không lưu
    $email255 = '030240240190' . str_repeat('a', 243) . '@stl.test';
    $this->actingAs($this->userA)
        ->patch(route('profile.update'), [
            'email' => $email255,
            'phone' => '0912345678',
            'preferred_contact_method' => 'email',
        ])
        ->assertSessionHasErrors('email')
        ->assertSessionMissing('success');

    $this->assertSame('030240240190@stl.test', $this->studentA->fresh()->email);
}

    /** TC_2 (PF04): Email rỗng (0 ký tự) và trùng SV_B (030240240187@stl.test) không phân biệt hoa/thường */
    public function test_tc_12_email_empty_and_case_insensitive_unique(): void
    {
        // (a) Biên dưới: rỗng
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '',
                'phone' => '0912345678',
                'preferred_contact_method' => 'email',
            ])
            ->assertSessionHasErrors('email')
            ->assertSessionMissing('success');

        // (b) Trùng lặp với SV_B (đổi hoa/thường)
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => strtoupper($this->studentB->email),
                'phone' => '0912345678',
                'preferred_contact-method' => 'email',
            ])
            ->assertSessionHasErrors('email')
            ->assertSessionMissing('success');

        $this->assertSame('030240240190@stl.test', $this->studentA->fresh()->email);
    }

    /** TC_3 (PF04): Đổi hoa/thường trên chính email 030240240190@stl.test và đồng nhất tài khoản */
    public function test_tc_13_email_casing_update_stays_consistent(): void
    {
        $casedEmail = '030240240190@STL.TEST';

        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => $casedEmail,
                'phone' => '0912345678',
                'preferred_contact_method' => 'email',
            ])
            ->assertSessionHasNoErrors();

        $this->actingAs($this->userA)->get('/profile')->assertOk();

        $studentEmail = $this->studentA->fresh()->email;
        $userEmail = $this->userA->fresh()->email;

        $this->assertSame(strtolower($casedEmail), strtolower($studentEmail));
        $this->assertSame(strtolower($studentEmail), strtolower($userEmail));
    }

    /** TC_4 (PF05): Biên độ dài SĐT liên hệ (9, 10, 11 chữ số) */
    public function test_tc_14_phone_length_boundary_9_10_11(): void
    {
        // (a) 9 số -> fail
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'phone' => '091234567',
                'preferred_contact_method' => 'email',
            ])
            ->assertSessionHasErrors('phone');

        // (b) 10 số -> pass
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'phone' => '0912345678',
                'preferred_contact_method' => 'email',
            ])
            ->assertSessionHasNoErrors();

        $this->assertSame('0912345678', $this->studentA->fresh()->phone);

        // (c) 11 số -> fail
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'phone' => '09123456789',
                'preferred_contact_method' => 'email',
            ])
            ->assertSessionHasErrors('phone');
    }

    /** TC_5 (PF05): Biên ký tự đầu không phải 0 và ký tự không phải số */
    public function test_tc_15_phone_leading_digit_and_non_numeric(): void
    {
        foreach (['1912345678', '091234567a'] as $invalidPhone) {
            $this->actingAs($this->userA)
                ->patch(route('profile.update'), [
                    'email' => '030240240190@stl.test',
                    'phone' => $invalidPhone,
                    'preferred_contact_method' => 'email',
                ])
                ->assertSessionHasErrors('phone')
                ->assertSessionMissing('success');
        }
    }

    /** TC_6 (PF06): Ưu tiên email khi SĐT rỗng (0 ký tự) */
    public function test_tc_16_preferred_email_allows_empty_phone(): void
    {
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'phone' => '',
                'preferred_contact_method' => 'email',
            ])
            ->assertSessionHasNoErrors();

        $this->actingAs($this->userA)->get('/profile')->assertOk();

        $phone = $this->studentA->fresh()->phone;
        $this->assertTrue($phone === null || $phone === '');
        $this->assertSame('email', $this->studentA->fresh()->preferred_contact_method);
    }

    /** TC_7 (PF06): Ưu tiên phone với SĐT rỗng (fail) và hợp lệ (pass) */
    public function test_tc_17_preferred_phone_requires_valid_phone(): void
    {
        // (a) Rỗng -> fail
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'phone' => '',
                'preferred_contact_method' => 'phone',
            ])
            ->assertSessionHasErrors('phone')
            ->assertSessionMissing('success');

        // (b) Hợp lệ -> pass
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'phone' => '0987654321',
                'preferred_contact_method' => 'phone',
            ])
            ->assertSessionHasNoErrors();

        $this->assertSame('phone', $this->studentA->fresh()->preferred_contact_method);
        $this->assertSame('0987654321', $this->studentA->fresh()->phone);
    }

    /** TC_8 (PF06): Từ chối giá trị preferred_contact ngoài tập cho phép */
    public function test_tc_18_rejects_invalid_preferred_contact_value(): void
    {
        $response = $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'phone' => '0912345678',
                'preferred_contact_method' => 'sms',
            ]);

        $response->assertSessionHasErrors('preferred_contact_method');
        $this->assertSame('email', $this->studentA->fresh()->preferred_contact_method);
    }

    /** TC_9 (PF07): Biên độ dài họ tên liên hệ khẩn cấp (100 pass / 101 fail) */
    public function test_tc_19_emergency_contact_name_boundary_100_and_101(): void
    {
        // (a) 100 ký tự -> pass
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'phone' => '0912345678',
                'preferred_contact_method' => 'email',
                'emergency_contact_name' => str_repeat('A', 100),
                'emergency_contact_phone' => '0901234567',
            ])
            ->assertSessionHasNoErrors();

        // (b) 101 ký tự -> fail
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'phone' => '0912345678',
                'preferred_contact_method' => 'email',
                'emergency_contact_name' => str_repeat('A', 101),
                'emergency_contact_phone' => '0901234567',
            ])
            ->assertSessionHasErrors('emergency_contact_name')
            ->assertSessionMissing('success');
    }

    /** TC_10 (PF07): Đồng bộ rỗng/đủ của người liên hệ khẩn cấp */
    public function test_tc_20_emergency_contact_sync_rules(): void
    {
        // (a) Cả hai rỗng -> pass
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'preferred_contact_method' => 'email',
                'emergency_contact_name' => null,
                'emergency_contact_phone' => null,
            ])
            ->assertSessionHasNoErrors();

        // (b) Chỉ có tên -> fail
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'preferred_contact_method' => 'email',
                'emergency_contact_name' => 'Nguyễn Văn C',
                'emergency_contact_phone' => '',
            ])
            ->assertSessionHasErrors('emergency_contact_phone');

        // (c) Chỉ có SĐT -> fail
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'preferred_contact_method' => 'email',
                'emergency_contact_name' => '',
                'emergency_contact_phone' => '0901234567',
            ])
            ->assertSessionHasErrors('emergency_contact_name');

        // (d) Có tên + SĐT 9 số -> fail
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'preferred_contact_method' => 'email',
                'emergency_contact_name' => 'Nguyễn Văn C',
                'emergency_contact_phone' => '090123456',
            ])
            ->assertSessionHasErrors('emergency_contact_phone');
    }

    /** TC_11 (PF08): Biên độ dài địa chỉ (0, 255 pass; 256 fail) */
    public function test_tc_21_address_length_boundary_0_255_256(): void
    {
        // (a) 0 ký tự -> pass
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'preferred_contact_method' => 'email',
                'address' => '',
            ])
            ->assertSessionHasNoErrors();

        // (b) 255 ký tự -> pass
        $addr255 = str_repeat('Đ', 255);
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'preferred_contact_method' => 'email',
                'address' => $addr255,
            ])
            ->assertSessionHasNoErrors();

        // (c) 256 ký tự -> fail
        $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => '030240240190@stl.test',
                'preferred_contact_method' => 'email',
                'address' => str_repeat('Đ', 256),
            ])
            ->assertSessionHasErrors('address')
            ->assertSessionMissing('success');
    }

    /** TC_12 (PF09): Không lưu bán phần (rollback) khi có trường vi phạm biên */
    public function test_tc_22_atomic_update_rolls_back_on_boundary_violation(): void
    {
        $addr255 = str_repeat('A', 255);
        $email255 = $this->validEmailOfLength(254) . 'x';

        $response = $this->actingAs($this->userA)
            ->patch(route('profile.update'), [
                'email' => $email255,
                'phone' => '0999888777',
                'address' => $addr255,
                'preferred_contact_method' => 'email',
            ]);

        $response->assertSessionHasErrors('email')
            ->assertSessionMissing('success');

        $this->actingAs($this->userA)->get('/profile')->assertOk();

        $student = $this->studentA->fresh();
        $this->assertSame('Địa chỉ cũ', $student->address);
        $this->assertSame('0912345678', $student->phone);
        $this->assertSame('030240240190@stl.test', $student->email);
    }
}