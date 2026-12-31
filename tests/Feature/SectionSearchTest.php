<?php

namespace Tests\Feature;

use App\Models\Course;
use App\Models\CourseSection;
use App\Models\Registration;
use App\Models\Student;
use App\Models\Term;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Hash;
use RuntimeException;
use Tests\TestCase;

class SectionSearchTest extends TestCase
{
    use RefreshDatabase;

    private const TEST_DB = 'uniportal_test';

    private const TERM_NAME = 'Học kỳ PHPUnit 2026';

    private User $user;
    private Term $activeTerm;

    /**
     * AN TOÀN: ép test chạy trên database riêng, trước khi RefreshDatabase xóa bảng.
     */
    public function createApplication()
    {
        $app = parent::createApplication();

        $app['config']->set('database.default', 'mysql');
        $app['config']->set('database.connections.mysql.url', null);
        $app['config']->set('database.connections.mysql.database', self::TEST_DB);

        if ($app['db']->connection()->getDatabaseName() !== self::TEST_DB) {
            throw new RuntimeException('Dừng test: không phải database test.');
        }

        return $app;
    }

    protected function setUp(): void
    {
        parent::setUp();

        $this->user = $this->makeStudent(1)->user;

        $this->activeTerm = $this->makeTerm('T_ACTIVE', self::TERM_NAME, true);
        $inactiveTerm = $this->makeTerm('T_OLD', 'Học kỳ cũ', false);

        $testing = Course::create(['code' => 'KT100', 'name' => 'Kiểm thử phần mềm', 'credits' => 3]);
        $quality = Course::create(['code' => 'DB200', 'name' => 'Đảm bảo chất lượng', 'credits' => 3]);
        // Mã môn QM777 không nằm trong mã lớp, để kiểm tra riêng chức năng tìm theo mã môn
        $network = Course::create(['code' => 'QM777', 'name' => 'Mạng máy tính', 'credits' => 4]);

        $open = $this->makeSection('LOP-A1', $testing, $this->activeTerm, 2);
        $full = $this->makeSection('LOP-B2', $quality, $this->activeTerm, 2);
        $this->makeSection('LOP-C3', $network, $this->activeTerm, 30);
        $this->makeSection('LOP-NHAP', $testing, $this->activeTerm, 30, 'draft');
        $this->makeSection('LOP-CU', $testing, $inactiveTerm, 30);

        // LOP-A1: 1 đăng ký hiệu lực + 1 đã hủy
        $this->register($this->makeStudent(2), $open, 'active');
        $this->register($this->makeStudent(3), $open, 'cancelled');

        // LOP-B2: đủ 2/2
        $this->register($this->makeStudent(4), $full, 'active');
        $this->register($this->makeStudent(5), $full, 'active');
    }

    // ---------- CS01 ----------

    public function test_tc_cs_01_hien_thi_ten_hoc_ky_mot_lan(): void
    {
        $html = $this->page();

        $this->assertSame(1, substr_count($html, self::TERM_NAME));
    }

    public function test_tc_cs_02_hien_thi_day_du_thong_tin_lop(): void
    {
        $row = $this->row($this->page(), 'LOP-A1');

        foreach (['LOP-A1', 'KT100', 'Kiểm thử phần mềm', 'Thứ 2', '08:00', '10:00', '<strong>3</strong>', '1/2', 'Còn chỗ'] as $text) {
            $this->assertStringContainsString($text, $row);
        }
    }

    public function test_tc_cs_03_si_so_chi_tinh_dang_ky_hieu_luc(): void
    {
        $this->assertStringContainsString('1/2', $this->row($this->page(), 'LOP-A1'));
    }

    public function test_tc_cs_04_chi_hien_thi_lop_da_cong_bo_cua_hoc_ky_hoat_dong(): void
    {
        $this->assertSame(['LOP-A1', 'LOP-B2', 'LOP-C3'], $this->codes($this->page()));
    }

    // ---------- CS02 ----------

    public function test_tc_cs_05_tim_theo_ma_lop(): void
    {
        $this->assertSame(['LOP-B2'], $this->codes($this->page('LOP-B2')));
    }

    public function test_tc_cs_06_tim_theo_ma_mon(): void
    {
        $this->assertSame(['LOP-C3'], $this->codes($this->page('QM777')));
    }

    public function test_tc_cs_07_tim_theo_ten_mon(): void
    {
        $this->assertSame(['LOP-A1'], $this->codes($this->page('Kiểm thử')));
    }

    public function test_tc_cs_08_tu_khoa_khong_khop(): void
    {
        $this->assertSame([], $this->codes($this->page('XYZ999')));
    }

    public function test_tc_cs_09_xoa_loc_tro_ve_danh_sach_ban_dau(): void
    {
        $before = $this->codes($this->page());
        $filtered = $this->page('LOP-B2');

        // Nút "Xóa lọc" phải dẫn về trang danh sách không kèm từ khóa
        $this->assertStringContainsString('href="'.route('sections.index').'"', $filtered);
        $this->assertSame($before, $this->codes($this->page()));
    }

    // ---------- CS03 ----------

    public function test_tc_cs_10_lop_con_cho_duoc_bam_dang_ky(): void
    {
        $row = $this->row($this->page(), 'LOP-A1');

        $this->assertStringContainsString('Còn chỗ', $row);
        $this->assertStringContainsString('<button', $row);
        $this->assertDoesNotMatchRegularExpression('/<button[^>]*\bdisabled\b/', $row);
    }

    public function test_tc_cs_11_lop_day_khong_cho_bam_dang_ky(): void
    {
        $row = $this->row($this->page(), 'LOP-B2');

        $this->assertStringContainsString('Đã đầy', $row);
        $this->assertStringContainsString('2/2', $row);
        $this->assertMatchesRegularExpression('/<button[^>]*\bdisabled\b/', $row);
    }

    // ---------- Hàm hỗ trợ ----------

    /** Mở trang /sections, có thể kèm từ khóa. */
    private function page(?string $keyword = null): string
    {
        $url = route('sections.index', $keyword === null ? [] : ['q' => $keyword]);

        return $this->actingAs($this->user)->get($url)->assertOk()->getContent();
    }

    /** Danh sách mã lớp đang hiển thị trong bảng (đã sắp xếp). */
    private function codes(string $html): array
    {
        preg_match_all('/<span class="course-code">(.*?)<\/span>/', $html, $matches);
        $codes = $matches[1];
        sort($codes);

        return $codes;
    }

    /** Lấy đúng dòng của một lớp trong bảng. */
    private function row(string $html, string $code): string
    {
        foreach (explode('</tr>', $html) as $row) {
            if (str_contains($row, '<span class="course-code">'.$code.'</span>')) {
                return $row;
            }
        }

        $this->fail("Không thấy lớp {$code} trên trang.");
    }

    private function makeStudent(int $n): Student
    {
        $user = User::create([
            'name' => "Sinh viên {$n}",
            'username' => "sv_search_{$n}",
            'email' => "sv_search_{$n}@test.edu.vn",
            'password' => Hash::make('password123'),
            'role' => 'student',
            'status' => 'active',
        ]);

        return Student::create([
            'user_id' => $user->id,
            'student_code' => '030899000'.$n,
            'full_name' => "Sinh viên {$n}",
            'department' => 'Công nghệ thông tin',
            'cohort' => 'K38',
            'email' => $user->email,
            'credit_balance' => 0,
        ]);
    }

    private function makeTerm(string $code, string $name, bool $active): Term
    {
        return Term::create([
            'code' => $code,
            'name' => $name,
            'open_at' => now()->subDays(2),
            'close_at' => now()->addDays(7),
            'cancel_deadline' => now()->addDays(14),
            'is_active' => $active,
        ]);
    }

    private function makeSection(string $code, Course $course, Term $term, int $capacity, string $status = 'published'): CourseSection
    {
        return CourseSection::create([
            'section_code' => $code,
            'course_id' => $course->id,
            'term_id' => $term->id,
            'capacity' => $capacity,
            'weekday' => 1,
            'start_time' => '08:00:00',
            'end_time' => '10:00:00',
            'room' => 'P101',
            'status' => $status,
        ]);
    }

    private function register(Student $student, CourseSection $section, string $status): void
    {
        Registration::create([
            'student_id' => $student->id,
            'section_id' => $section->id,
            'status' => $status,
        ]);
    }
}
