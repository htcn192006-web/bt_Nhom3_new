<?php

namespace Tests\Regression;

use App\Services\CreditLoadPolicy;
use App\Services\PrerequisiteChecker;
use App\Services\RegistrationEligibilityService;
use App\Services\ScheduleConflictChecker;
use PHPUnit\Framework\TestCase;
use Tests\Support\Stubs\CourseResultProviderStub;

class RegistrationEligibilityServiceTest extends TestCase
{
    private function makeService(array $passedCourseIds): RegistrationEligibilityService
    {
        return new RegistrationEligibilityService(
            new CreditLoadPolicy(),
            new ScheduleConflictChecker(),
            new PrerequisiteChecker(),
            new CourseResultProviderStub($passedCourseIds),
        );
    }

    // INT-REG-01: Đầu vào tín chỉ không hợp lệ
    public function test_tu_choi_khi_dau_vao_tin_chi_khong_hop_le(): void
    {
        $service = $this->makeService([101, 205]);

        $result = $service->evaluate(
            studentId: 1,
            currentCredits: 12,
            requestedCredits: 0,
            registeredSlots: [],
            candidateSlot: ['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00'],
            requiredCourseIds: [101],
        );

        $this->assertFalse($result['allowed']);
        $this->assertSame('REG_CREDIT_INPUT', $result['code']);
    }

    // INT-REG-02: Vượt quá giới hạn 30 tín chỉ
    public function test_tu_choi_khi_vuot_gioi_han_tin_chi(): void
    {
        $service = $this->makeService([101]);

        $result = $service->evaluate(
            studentId: 1,
            currentCredits: 28,
            requestedCredits: 4,
            registeredSlots: [],
            candidateSlot: ['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00'],
            requiredCourseIds: [101],
        );

        $this->assertFalse($result['allowed']);
        $this->assertSame('REG_CREDIT_LIMIT', $result['code']);
    }

    // INT-REG-03: Tín chỉ hợp lệ nhưng trùng lịch học
    public function test_tu_choi_khi_trung_lich_hoc(): void
    {
        $service = $this->makeService([101]);

        $result = $service->evaluate(
            studentId: 1,
            currentCredits: 12,
            requestedCredits: 3,
            registeredSlots: [
                ['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00'],
            ],
            candidateSlot: ['weekday' => 2, 'start_time' => '09:00', 'end_time' => '11:00'],
            requiredCourseIds: [101],
        );

        $this->assertFalse($result['allowed']);
        $this->assertSame('REG_SCHEDULE_CONFLICT', $result['code']);
    }

    // INT-REG-04: Tín chỉ & lịch hợp lệ nhưng thiếu môn tiên quyết (dùng Stub)
    public function test_tu_choi_khi_thieu_hoc_phan_tien_quyet(): void
    {
        $service = $this->makeService([101]); // Thiếu 205

        $result = $service->evaluate(
            studentId: 1,
            currentCredits: 12,
            requestedCredits: 3,
            registeredSlots: [
                ['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00'],
            ],
            candidateSlot: ['weekday' => 3, 'start_time' => '13:00', 'end_time' => '15:00'],
            requiredCourseIds: [101, 205],
        );

        $this->assertFalse($result['allowed']);
        $this->assertSame('REG_PREREQUISITE', $result['code']);
    }

    // INT-REG-05: Tất cả điều kiện đều hợp lệ (đủ tiên quyết qua Stub)
    public function test_cho_phep_dang_ky_khi_thoa_man_tat_ca_dieu_kien(): void
    {
        $service = $this->makeService([101, 205, 310]); // Đã đạt đủ 101, 205

        $result = $service->evaluate(
            studentId: 1,
            currentCredits: 12,
            requestedCredits: 3,
            registeredSlots: [
                ['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00'],
            ],
            candidateSlot: ['weekday' => 2, 'start_time' => '10:00', 'end_time' => '12:00'],
            requiredCourseIds: [101, 205],
        );

        $this->assertTrue($result['allowed']);
        $this->assertNull($result['code']);
        $this->assertSame(15, $result['details']['total_credits'] ?? null);
    }

    // INT-REG-06: Vi phạm đồng thời tín chỉ và trùng lịch -> ưu tiên báo lỗi tín chỉ
    public function test_uu_tien_tin_chi_truoc_trung_lich(): void
    {
        $service = $this->makeService([101]);

        $result = $service->evaluate(
            studentId: 1,
            currentCredits: 28,
            requestedCredits: 4,
            registeredSlots: [
                ['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00'],
            ],
            candidateSlot: ['weekday' => 2, 'start_time' => '09:00', 'end_time' => '11:00'],
            requiredCourseIds: [101],
        );

        $this->assertFalse($result['allowed']);
        $this->assertSame('REG_CREDIT_LIMIT', $result['code']);
    }

    // INT-REG-07: Vi phạm đồng thời trùng lịch và thiếu tiên quyết -> ưu tiên báo lỗi trùng lịch
    public function test_uu_tien_trung_lich_truoc_tien_quyet(): void
    {
        $service = $this->makeService([101]); // Thiếu 205

        $result = $service->evaluate(
            studentId: 1,
            currentCredits: 12,
            requestedCredits: 3,
            registeredSlots: [
                ['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00'],
            ],
            candidateSlot: ['weekday' => 2, 'start_time' => '09:00', 'end_time' => '11:00'],
            requiredCourseIds: [101, 205],
        );

        $this->assertFalse($result['allowed']);
        $this->assertSame('REG_SCHEDULE_CONFLICT', $result['code']);
    }
}