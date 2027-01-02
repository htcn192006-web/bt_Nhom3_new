<?php

namespace Tests\Feature;

use App\Models\Student;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Facades\DB;
use Tests\TestCase;


class ProfilePasswordTest extends TestCase
{
    use RefreshDatabase;


    // TC_PW_01: Đổi mật khẩu thành công
    public function test_pw01_change_password_success(): void
    {
        $user = User::factory()->create([
            'role' => 'student',
            'password' => 'Lab@12345',
        ]);

        $response = $this
            ->actingAs($user)
            ->put('/profile/password', [
                'current_password' => 'Lab@12345',
                'password' => 'NewPass123',
                'password_confirmation' => 'NewPass123',
            ]);

        $response->assertSessionHas(
            'success',
            'Mật khẩu đã được thay đổi.'
        );

        $this->assertTrue(
            Hash::check(
                'NewPass123',
                $user->fresh()->password
            )
        );
    }


    // TC_PW_02: Sai mật khẩu hiện tại
    public function test_pw02_reject_wrong_current_password(): void
    {
        $user = User::factory()->create([
            'role' => 'student',
            'password' => 'Lab@12345',
        ]);

        $response = $this
            ->actingAs($user)
            ->put('/profile/password', [
                'current_password' => 'Wrong123',
                'password' => 'NewPass123',
                'password_confirmation' => 'NewPass123',
            ]);

        $response->assertSessionHasErrors('current_password');
    }


    // TC_PW_03: Mật khẩu dưới 8 ký tự
    public function test_pw03_reject_password_shorter_than_8_characters(): void
    {
        $user = User::factory()->create([
            'role' => 'student',
            'password' => 'Lab@12345',
        ]);

        $response = $this
            ->actingAs($user)
            ->put('/profile/password', [
                'current_password' => 'Lab@12345',
                'password' => 'Abc1234',
                'password_confirmation' => 'Abc1234',
            ]);

        $response->assertSessionHasErrors('password');
    }


    // TC_PW_04: Mật khẩu đúng 8 ký tự
    public function test_pw04_accept_password_with_8_characters(): void
    {
        $user = User::factory()->create([
            'role' => 'student',
            'password' => 'Lab@12345',
        ]);

        $response = $this
            ->actingAs($user)
            ->put('/profile/password', [
                'current_password' => 'Lab@12345',
                'password' => 'Abc12345',
                'password_confirmation' => 'Abc12345',
            ]);

        $response->assertSessionHasNoErrors();
    }


    // TC_PW_05: Mật khẩu 64 ký tự
    public function test_pw05_accept_password_with_64_characters(): void
    {
        $user = User::factory()->create([
            'role' => 'student',
            'password' => 'Lab@12345',
        ]);

        $password = str_repeat('Abc123', 10) . 'Abcd';

        $response = $this
            ->actingAs($user)
            ->put('/profile/password', [
                'current_password' => 'Lab@12345',
                'password' => $password,
                'password_confirmation' => $password,
            ]);

        $response->assertSessionHasNoErrors();
    }


    // TC_PW_06: Mật khẩu > 64 ký tự
    public function test_pw06_reject_password_longer_than_64_characters(): void
{
    $user = User::factory()->create([
        'role' => 'student',
        'password' => 'Lab@12345',
    ]);

    $password = str_repeat('Abc123', 10) . 'Abcde';

    $response = $this
        ->actingAs($user)
        ->put('/profile/password', [
            'current_password' => 'Lab@12345',
            'password' => $password,
            'password_confirmation' => $password,
        ]);

    $response->assertSessionHasErrors('password');
}


    // TC_PW_07: Không chứa chữ
    public function test_pw07_reject_password_without_letters(): void
    {
        $user = User::factory()->create([
            'role' => 'student',
            'password' => 'Lab@12345',
        ]);

        $response = $this
            ->actingAs($user)
            ->put('/profile/password', [
                'current_password' => 'Lab@12345',
                'password' => '12345678',
                'password_confirmation' => '12345678',
            ]);

        $response->assertSessionHasErrors('password');
    }


    // TC_PW_08: Không chứa số
    public function test_pw08_reject_password_without_numbers(): void
    {
        $user = User::factory()->create([
            'role' => 'student',
            'password' => 'Lab@12345',
        ]);

        $response = $this
            ->actingAs($user)
            ->put('/profile/password', [
                'current_password' => 'Lab@12345',
                'password' => 'Password',
                'password_confirmation' => 'Password',
            ]);

        $response->assertSessionHasErrors('password');
    }


    // TC_PW_09: Xác nhận mật khẩu không khớp
    public function test_pw09_password_confirmation_not_match(): void
    {
        $user = User::factory()->create([
            'role' => 'student',
            'password' => 'Lab@12345',
        ]);

        $response = $this
            ->actingAs($user)
            ->put('/profile/password', [
                'current_password' => 'Lab@12345',
                'password' => 'NewPass123',
                'password_confirmation' => 'NewPass124',
            ]);

        $response->assertSessionHasErrors('password');
    }


    // TC_PW_10: Không cho dùng lại mật khẩu cũ
    public function test_pw10_reject_old_password_reuse(): void
    {
        $user = User::factory()->create([
            'role' => 'student',
            'password' => 'Lab@12345',
        ]);

        $response = $this
            ->actingAs($user)
            ->put('/profile/password', [
                'current_password' => 'Lab@12345',
                'password' => 'Lab@12345',
                'password_confirmation' => 'Lab@12345',
            ]);

        $response->assertSessionHasErrors('password');
    }


    // TC_PW_11: Password lưu dạng hash
    public function test_pw11_password_saved_as_hash(): void
    {
        $user = User::factory()->create([
            'role' => 'student',
            'password' => 'Lab@12345',
        ]);

        $this
            ->actingAs($user)
            ->put('/profile/password', [
                'current_password' => 'Lab@12345',
                'password' => 'NewPass123',
                'password_confirmation' => 'NewPass123',
            ]);

        $this->assertNotEquals(
            'NewPass123',
            $user->fresh()->password
        );

        $this->assertTrue(
            Hash::check(
                'NewPass123',
                $user->fresh()->password
            )
        );
    }


 // TC_PW_12: Kiểm tra session sau đổi mật khẩu
public function test_pw12_other_sessions_are_removed(): void
{
    // Chuyển riêng test này sang database session
    config(['session.driver' => 'database']);
    app('session')->forgetDrivers();

    $user = User::factory()->create([
        'role' => 'student',
        'password' => 'Lab@12345',
    ]);

    $otherUser = User::factory()->create([
        'role' => 'student',
        'password' => 'Other123',
    ]);

    // Tạo hai session khác của cùng tài khoản
    DB::table('sessions')->insert([
        [
            'id' => 'other_session_1',
            'user_id' => $user->id,
            'ip_address' => '127.0.0.1',
            'user_agent' => 'Test Browser',
            'payload' => '',
            'last_activity' => time(),
        ],
        [
            'id' => 'other_session_2',
            'user_id' => $user->id,
            'ip_address' => '127.0.0.1',
            'user_agent' => 'Test Browser',
            'payload' => '',
            'last_activity' => time(),
        ],
        [
            'id' => 'unrelated_session',
            'user_id' => $otherUser->id,
            'ip_address' => '127.0.0.1',
            'user_agent' => 'Test Browser',
            'payload' => '',
            'last_activity' => time(),
        ],
    ]);

    $response = $this
        ->actingAs($user)
        ->put('/profile/password', [
            'current_password' => 'Lab@12345',
            'password' => 'NewPass123',
            'password_confirmation' => 'NewPass123',
        ]);

    $response->assertSessionHas(
        'success',
        'Mật khẩu đã được thay đổi.'
    );

    // Lấy ID session hiện tại sau request
    $currentSessionId = session()->getId();

    // Session hiện tại phải được lưu lại
    $this->assertDatabaseHas('sessions', [
        'id' => $currentSessionId,
        'user_id' => $user->id,
    ]);

    // Các session khác của cùng tài khoản phải bị xóa
    $this->assertDatabaseMissing('sessions', [
        'id' => 'other_session_1',
    ]);

    $this->assertDatabaseMissing('sessions', [
        'id' => 'other_session_2',
    ]);

    // Session của tài khoản khác không bị ảnh hưởng
    $this->assertDatabaseHas('sessions', [
        'id' => 'unrelated_session',
        'user_id' => $otherUser->id,
    ]);
}

    // TC_PW_13: Đăng nhập lại sau khi đổi mật khẩu
    public function test_pw13_old_password_cannot_login(): void
    {
        $user = User::factory()->create([
            'username' => '030240240159',
            'role' => 'student',
            'password' => 'Lab@12345',
        ]);

        $this
            ->actingAs($user)
            ->put('/profile/password', [
                'current_password' => 'Lab@12345',
                'password' => 'NewPass123',
                'password_confirmation' => 'NewPass123',
            ]);

        auth()->logout();

        $this->post('/login', [
            'login' => '030240240159',
            'password' => 'Lab@12345',
        ])
        ->assertSessionHasErrors('login');


        $this->post('/login', [
            'login' => '030240240159',
            'password' => 'NewPass123',
        ])
        ->assertRedirect('/dashboard');
    }
}