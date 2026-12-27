<?php

namespace Tests\Regression;

use App\Services\CreditLoadPolicy;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class CreditLoadPolicyTest extends TestCase
{
    public static function creditCases(): array
    {
        // [current, requested, allowed, code, total]
        return [
            'TC01 gia tri thong thuong' => [12, 3, true, null, 15],
            'TC02 bien duoi hop le' => [0, 1, true, null, 1],
            'TC03 tong 29, duoi gioi han' => [26, 3, true, null, 29],
            'TC04 tong 30, dung gioi han' => [27, 3, true, null, 30],
            'TC05 tong 31, vuot gioi han' => [28, 3, false, 'REG_CREDIT_LIMIT', 31],
            'TC06 current am' => [-1, 3, false, 'REG_CREDIT_INPUT', null],
            'TC07 requested bang 0' => [12, 0, false, 'REG_CREDIT_INPUT', null],
            'TC08 requested am' => [12, -1, false, 'REG_CREDIT_INPUT', null],
            'TC09 loi dau vao uu tien hon vuot gioi han' => [-1, 40, false, 'REG_CREDIT_INPUT', null],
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
        $this->assertSame(30, $result['max_credits']);
        $this->assertSame($current, $result['current_credits']);
        $this->assertSame($requested, $result['requested_credits']);

        // Dac ta khong quy dinh total_credits khi dau vao khong hop le
        if ($total !== null) {
            $this->assertSame($total, $result['total_credits']);
        }
    }
}