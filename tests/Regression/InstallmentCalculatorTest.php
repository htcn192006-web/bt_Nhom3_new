<?php

namespace Tests\Regression;

use App\Services\InstallmentCalculator;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;
use InvalidArgumentException;

class InstallmentCalculatorTest extends TestCase
{
    public static function installmentCases(): array
    {
        return [
            'tong_tien_0_chia_1_dot' => [0, 1, [0]],
            'tong_tien_0_chia_12_dot' => [0, 12, array_fill(0, 12, 0)],
            'mot_dot_chia_het' => [1_200_000, 1, [1_200_000]],
            'nhieu_dot_chia_het' => [1_200_000, 3, [400_000, 400_000, 400_000]],
            'toi_da_12_dot_chia_het' => [1_200_000, 12, array_fill(0, 12, 100_000)],
            'tong_nho_hon_so_dot_du_1' => [1, 3, [1, 0, 0]],
            'tong_nho_hon_so_dot_du_2' => [2, 3, [1, 1, 0]],
            'khong_chia_het_du_1_dong' => [1_000_000, 3, [333_334, 333_333, 333_333]],
            'khong_chia_het_du_2_dong' => [1_000_001, 3, [333_334, 333_334, 333_333]],
            'khong_chia_het_12_dot_du_10' => [10, 12, [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0]],
            'mot_dot_so_le' => [1_000_001, 1, [1_000_001]],
        ];
    }
    public static function invalidInstallmentCases(): array
    {
        return [
            'tong_tien_am' => [-1, 3],
            'so_dot_bang_0' => [1_200_000, 0],
            'so_dot_am' => [1_200_000, -1],
            'so_dot_lon_hon_12' => [1_200_000, 13],
            'tong_0_va_so_dot_0' => [0, 0],
            'tong_0_va_so_dot_13' => [0, 13],
        ];
    }

    #[DataProvider('installmentCases')]
    public function test_it_splits_the_total_exactly(int $total, int $parts, array $expected): void
    {
        $result = (new InstallmentCalculator)->split($total, $parts);

        $this->assertSame($expected, $result);
        $this->assertSame($total, array_sum($result));
    }
    #[DataProvider('invalidInstallmentCases')]
    public function test_it_throws_on_invalid_input(int $total, int $parts): void
    {
        $this->expectException(InvalidArgumentException::class);

        (new InstallmentCalculator)->split($total, $parts);
    }
}
