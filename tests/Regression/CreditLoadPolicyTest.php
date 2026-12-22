<?php

namespace Tests\Unit;

use App\Services\CreditLoadPolicy;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class CreditLoadPolicyTest extends TestCase
{
    public static function creditCases(): array
    {
        return [
            // Nhom 1: Kiem thu phan vung tuong duong
            'dang ky hop le khi tong tin chi nho hon 30' => [10, 5, true, null, 15],
            'tu choi dang ky khi tong tin chi vuot 30' => [25, 6, false, 'REG_CREDIT_LIMIT', 31],
            'tu choi khi so tin chi hien tai am' => [-1, 5, false, 'REG_CREDIT_INPUT', null],
            'tu choi khi so tin chi muon dang ky bang 0' => [10, 0, false, 'REG_CREDIT_INPUT', 10],
            'tu choi khi so tin chi muon dang ky am' => [10, -2, false, 'REG_CREDIT_INPUT', 8],

            // Nhom 2: Kiem thu gia tri bien
            'cho phep khi tong tin chi bang 30' => [29, 1, true, null, 30],
            'tu choi khi tong tin chi bang 31' => [30, 1, false, 'REG_CREDIT_LIMIT', 31],
            'tu choi khi tong tin chi bang 32' => [30, 2, false, 'REG_CREDIT_LIMIT', 32],
            'cho phep khi so tin chi hien tai bang 0' => [0, 1, true, null, 1],
            'cho phep khi so tin chi muon dang ky bang 1' => [10, 1, true, null, 11],

            // Nhom 3: Kiem thu bang quyet dinh
            'tu choi khi ca hai tham so deu khong hop le' => [-1, 0, false, 'REG_CREDIT_INPUT', -1],
            'cho phep khi tong tin chi bang dung gioi han toi da' => [20, 10, true, null, 30],
        ];
    }

    #[DataProvider('creditCases')]
    public function test_it_evaluates_sample_credit_cases(
        int $current,
        int $requested,
        bool $allowed,
        ?string $code,
        ?int $total,
    ): void {
        $result = (new CreditLoadPolicy)->evaluate($current, $requested);

        $this->assertSame($allowed, $result['allowed']);
        $this->assertSame($code, $result['code']);
        $this->assertSame($current, $result['current_credits']);
        $this->assertSame($requested, $result['requested_credits']);
       if ($total !== null) {
        $this->assertSame($total, $result['total_credits']);
        }
        $this->assertSame(30, $result['max_credits']);
    }
}
