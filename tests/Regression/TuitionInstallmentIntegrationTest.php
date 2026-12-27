<?php

namespace Tests\Regression;

use App\Services\InstallmentCalculator;
use App\Services\TuitionCalculator;
use InvalidArgumentException;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class TuitionInstallmentIntegrationTest extends TestCase
{
    public static function tuitionAndInstallmentCases(): array
    {
        return [
            'four credits with no balance in one installment' => [
                4, 0, 1, [
                    'base' => 1_800_000,
                    'creditBalance' => 0,
                    'total' => 1_800_000,
                    'installments' => [1_800_000],
                ],
            ],
            'four credits with 100000 balance split three ways' => [
                4, 100_000, 3, [
                    'base' => 1_800_000,
                    'creditBalance' => 100_000,
                    'total' => 1_700_000,
                    'installments' => [566_667, 566_667, 566_666],
                ],
            ],
            'balance above the tuition base' => [
                4, 2_000_000, 3, [
                    'base' => 1_800_000,
                    'creditBalance' => 2_000_000,
                    'total' => 0,
                    'installments' => [0, 0, 0],
                ],
            ],
            '150000 balance is applied without rounding' => [
                4, 150_000, 3, [
                    'base' => 1_800_000,
                    'creditBalance' => 150_000,
                    'total' => 1_650_000,
                    'installments' => [550_000, 550_000, 550_000],
                ],
            ],
        ];
    }

    #[DataProvider('tuitionAndInstallmentCases')]
    public function test_tuition_result_is_split_into_installments(
        int $credits,
        int $creditBalance,
        int $numberOfInstallments,
        array $expected,
    ): void {
        $actual = $this->calculateAndSplit($credits, $creditBalance, $numberOfInstallments);

        $this->assertSame($expected, $actual);
        $this->assertSame($actual['total'], array_sum($actual['installments']));
    }

    public static function invalidInstallmentCounts(): array
    {
        return [
            'zero installments' => [0],
            'negative installments' => [-1],
            'more than twelve installments' => [13],
        ];
    }

    #[DataProvider('invalidInstallmentCounts')]
    public function test_invalid_installment_count_is_rejected_after_tuition_calculation(
        int $numberOfInstallments,
    ): void {
        $tuition = (new TuitionCalculator)->calculate(4, 100_000);

        $this->expectException(InvalidArgumentException::class);

        (new InstallmentCalculator)->split($tuition['total'], $numberOfInstallments);
    }

    /** @return array{base: int, creditBalance: int, total: int, installments: array<int, int>} */
    private function calculateAndSplit(int $credits, int $creditBalance, int $numberOfInstallments): array
    {
        $tuition = (new TuitionCalculator)->calculate($credits, $creditBalance);
        $installments = (new InstallmentCalculator)->split($tuition['total'], $numberOfInstallments);

        return [...$tuition, 'installments' => $installments];
    }
}
