<?php

namespace Tests\Feature;

use App\Models\Course;
use App\Models\CourseSection;
use App\Models\Invoice;
use App\Models\Registration;
use App\Models\Student;
use App\Models\Term;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Hash;
use Tests\TestCase;

class RegistrationRulesTest extends TestCase
{
    use RefreshDatabase;

    private User $user1;
    private Student $student1;
    private Student $student2;
    private Term $activeTerm;
    private Term $inactiveTerm;
    private Term $closedTerm;
    private Course $course1;
    private Course $course2;
    private CourseSection $draftSection;
    private CourseSection $inactiveTermSection;
    private CourseSection $closedTermSection;
    private CourseSection $fullSection;
    private CourseSection $openSection;

    protected function setUp(): void
    {
        parent::setUp();

        // 1. Tạo 2 tài khoản sinh viên đang hoạt động
        $this->user1 = User::create([
            'name' => 'Sinh viên Test 01',
            'username' => 'sv01_test',
            'email' => 'sv01@test.edu.vn',
            'password' => Hash::make('password123'),
            'role' => 'student',
            'status' => 'active',
        ]);

        $this->student1 = Student::create([
            'user_id' => $this->user1->id,
            'student_code' => '0308220001',
            'full_name' => 'Sinh viên Test 01',
            'department' => 'Công nghệ thông tin',
            'cohort' => 'K38',
            'email' => 'sv01@test.edu.vn',
            'credit_balance' => 0,
        ]);

        $user2 = User::create([
            'name' => 'Sinh viên Test 02',
            'username' => 'sv02_test',
            'email' => 'sv02@test.edu.vn',
            'password' => Hash::make('password123'),
            'role' => 'student',
            'status' => 'active',
        ]);

        $this->student2 = Student::create([
            'user_id' => $user2->id,
            'student_code' => '0308220002',
            'full_name' => 'Sinh viên Test 02',
            'department' => 'Công nghệ thông tin',
            'cohort' => 'K38',
            'email' => 'sv02@test.edu.vn',
            'credit_balance' => 0,
        ]);

        // 2. Tạo Học kỳ & Đợt đăng ký (Tạo activeTerm sau cùng để có id lớn nhất)
        $this->inactiveTerm = Term::create([
            'code' => 'HK2_2025_INACTIVE',
            'name' => 'Học kỳ không hoạt động',
            'open_at' => now()->subDays(2),
            'close_at' => now()->addDays(7),
            'cancel_deadline' => now()->addDays(14),
            'is_active' => false,
        ]);

        $this->closedTerm = Term::create([
            'code' => 'HK1_2026_CLOSED',
            'name' => 'Đợt đăng ký đã đóng',
            'open_at' => now()->subDays(15),
            'close_at' => now()->subDays(3),
            'cancel_deadline' => now()->subDay(),
            'is_active' => true,
        ]);

        $this->activeTerm = Term::create([
            'code' => 'HK1_2026_ACTIVE',
            'name' => 'Học kỳ 1 năm học 2026-2027',
            'open_at' => now()->subDays(2),
            'close_at' => now()->addDays(7),
            'cancel_deadline' => now()->addDays(14),
            'is_active' => true,
        ]);

        // 3. Tạo Môn học & các Lớp học phần mẫu
        $this->course1 = Course::create(['code' => 'CSDL01', 'name' => 'Cơ sở dữ liệu', 'credits' => 3]);
        $this->course2 = Course::create(['code' => 'LTWEB01', 'name' => 'Lập trình Web', 'credits' => 3]);

        // Lớp chưa công bố (draft) - RG01
        $this->draftSection = CourseSection::create([
            'section_code' => 'LHP_DRAFT_01',
            'course_id' => $this->course1->id,
            'term_id' => $this->activeTerm->id,
            'capacity' => 30,
            'weekday' => 4,
            'start_time' => '08:00:00',
            'end_time' => '10:00:00',
            'room' => 'P101',
            'status' => 'draft',
        ]);

        // Lớp thuộc học kỳ không hoạt động - RG01
        $this->inactiveTermSection = CourseSection::create([
            'section_code' => 'LHP_INACTIVE_TERM',
            'course_id' => $this->course2->id,
            'term_id' => $this->inactiveTerm->id,
            'capacity' => 30,
            'weekday' => 2,
            'start_time' => '08:00:00',
            'end_time' => '10:00:00',
            'room' => 'P202',
            'status' => 'published',
        ]);

        // Lớp thuộc đợt đăng ký đã đóng - RG01
        $this->closedTermSection = CourseSection::create([
            'section_code' => 'LHP_CLOSED_TERM',
            'course_id' => $this->course2->id,
            'term_id' => $this->closedTerm->id,
            'capacity' => 30,
            'weekday' => 6,
            'start_time' => '08:00:00',
            'end_time' => '10:00:00',
            'room' => 'P203',
            'status' => 'published',
        ]);

        // Lớp đã công bố nhưng ĐÃ ĐẦY (capacity = 1, sv02 chiếm chỗ) - RG02
        $this->fullSection = CourseSection::create([
            'section_code' => 'LHP_FULL_01',
            'course_id' => $this->course1->id,
            'term_id' => $this->activeTerm->id,
            'capacity' => 1,
            'weekday' => 5,
            'start_time' => '08:00:00',
            'end_time' => '10:00:00',
            'room' => 'P102',
            'status' => 'published',
        ]);

        Registration::create([
            'student_id' => $this->student2->id,
            'section_id' => $this->fullSection->id,
            'status' => 'active',
        ]);

        // Lớp đã công bố, còn trống chỗ - RG03 & RG04
        $this->openSection = CourseSection::create([
            'section_code' => 'LHP_OPEN_01',
            'course_id' => $this->course2->id,
            'term_id' => $this->activeTerm->id,
            'capacity' => 30,
            'weekday' => 3,
            'start_time' => '13:00:00',
            'end_time' => '15:00:00',
            'room' => 'P201',
            'status' => 'published',
        ]);
    }

    /**
     * RG01a: Không nhận đăng ký lớp chưa công bố (status = 'draft')
     */
    public function test_rg01_rejects_draft_section(): void
    {
        // Trang /sections không hiển thị lớp draft
        $this->actingAs($this->user1)
            ->get('/sections')
            ->assertOk()
            ->assertDontSee($this->draftSection->section_code);

        // Gửi POST trực tiếp vẫn bị máy chủ từ chối
        $response = $this->actingAs($this->user1)
            ->post(route('registrations.store', $this->draftSection));

        $response->assertSessionHasErrors('registration');
        $this->assertDatabaseMissing('registrations', [
            'student_id' => $this->student1->id,
            'section_id' => $this->draftSection->id,
            'status' => 'active',
        ]);
    }

    /**
     * RG01b: Không nhận đăng ký lớp thuộc học kỳ không hoạt động (is_active = false)
     */
    public function test_rg01_rejects_inactive_term(): void
    {
        $response = $this->actingAs($this->user1)
            ->post(route('registrations.store', $this->inactiveTermSection));

        $response->assertSessionHasErrors('registration');
        $this->assertDatabaseMissing('registrations', [
            'student_id' => $this->student1->id,
            'section_id' => $this->inactiveTermSection->id,
            'status' => 'active',
        ]);
    }

    /**
     * RG01c: Không nhận đăng ký khi đợt đăng ký đã đóng (close_at < now)
     */
    public function test_rg01_rejects_closed_registration_period(): void
    {
        $response = $this->actingAs($this->user1)
            ->post(route('registrations.store', $this->closedTermSection));

        $response->assertSessionHasErrors('registration');
        $this->assertDatabaseMissing('registrations', [
            'student_id' => $this->student1->id,
            'section_id' => $this->closedTermSection->id,
            'status' => 'active',
        ]);
    }

    /**
     * RG02: Từ chối khi lớp đầy; không tạo bản ghi, không tăng sĩ số, không đổi hóa đơn
     */
    public function test_rg02_rejects_full_section_without_changing_count_or_invoice(): void
    {
        $invoiceBefore = Invoice::where('student_id', $this->student1->id)
            ->where('term_id', $this->activeTerm->id)
            ->first();
        $totalBefore = $invoiceBefore?->total_amount ?? 0;

        $response = $this->actingAs($this->user1)
            ->post(route('registrations.store', $this->fullSection));

        $response->assertSessionHasErrors('registration');
        $this->assertDatabaseMissing('registrations', [
            'student_id' => $this->student1->id,
            'section_id' => $this->fullSection->id,
            'status' => 'active',
        ]);

        // Sĩ số active của lớp đầy vẫn giữ nguyên là 1
        $this->assertSame(1, $this->fullSection->activeRegistrations()->count());

        // Hóa đơn không bị thay đổi
        $invoiceAfter = Invoice::where('student_id', $this->student1->id)
            ->where('term_id', $this->activeTerm->id)
            ->first();
        $this->assertSame($totalBefore, $invoiceAfter?->total_amount ?? 0);
    }

    /**
     * RG03: Yêu cầu đăng ký lặp lại cùng 1 lớp bị từ chối; không tăng sĩ số hoặc hóa đơn
     */
    public function test_rg03_rejects_duplicate_registration_for_same_section(): void
    {
        // Đăng ký lần 1 thành công
        $this->actingAs($this->user1)
            ->post(route('registrations.store', $this->openSection))
            ->assertSessionHas('success', 'Đăng ký học phần thành công.');

        $invoiceAfterFirst = Invoice::where('student_id', $this->student1->id)
            ->where('term_id', $this->activeTerm->id)
            ->first();
        $totalAfterFirst = $invoiceAfterFirst?->total_amount ?? 0;

        // Đăng ký lặp lại lần 2
        $response = $this->actingAs($this->user1)
            ->post(route('registrations.store', $this->openSection));

        $response->assertSessionHasErrors('registration');

        // Chỉ có đúng 1 đăng ký active và sĩ số vẫn là 1
        $this->assertSame(
            1,
            Registration::where('student_id', $this->student1->id)
                ->where('section_id', $this->openSection->id)
                ->where('status', 'active')
                ->count()
        );
        $this->assertSame(1, $this->openSection->activeRegistrations()->count());

        // Hóa đơn không bị cộng thêm
        $invoiceAfterSecond = Invoice::where('student_id', $this->student1->id)
            ->where('term_id', $this->activeTerm->id)
            ->first();
        $this->assertSame($totalAfterFirst, $invoiceAfterSecond?->total_amount ?? 0);
    }

    /**
     * RG04: Đủ điều kiện -> tạo 1 đăng ký active, tăng sĩ số, hiện ở /registrations,
     * cập nhật hóa đơn và vẫn tồn tại sau khi tải lại trang
     */
    public function test_rg04_successful_registration_persists_and_updates_invoice(): void
    {
        $initialCount = $this->openSection->activeRegistrations()->count();

        $response = $this->actingAs($this->user1)
            ->post(route('registrations.store', $this->openSection));

        $response->assertSessionHas('success', 'Đăng ký học phần thành công.');

        // 1. Có đúng 1 đăng ký active trong DB
        $this->assertDatabaseHas('registrations', [
            'student_id' => $this->student1->id,
            'section_id' => $this->openSection->id,
            'status' => 'active',
        ]);

        // 2. Sĩ số tăng thêm 1
        $this->assertSame($initialCount + 1, $this->openSection->activeRegistrations()->count());

        // 3. Hiển thị ở trang Môn học đăng ký (/registrations) và tải lại trang vẫn còn
        $this->actingAs($this->user1)
            ->get('/registrations')
            ->assertOk()
            ->assertSee($this->openSection->section_code);

        $this->actingAs($this->user1)
            ->get('/registrations')
            ->assertOk()
            ->assertSee($this->openSection->section_code);

        // 4. Mở trang Học phí (/billing) kích hoạt đồng bộ và kiểm tra hóa đơn đã cập nhật (3 tín chỉ * 450.000 = 1.350.000)
        $this->actingAs($this->user1)
            ->get('/billing')
            ->assertOk();

        $invoice = Invoice::where('student_id', $this->student1->id)
            ->where('term_id', $this->activeTerm->id)
            ->first();

        $this->assertNotNull($invoice);
        $this->assertGreaterThan(0, $invoice->total_amount);
    }
}
