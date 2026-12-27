<?php

namespace Tests\Regression;

use App\Services\TuitionCalculator;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class TuitionCalculatorTest extends TestCase
{
    public static function tuitionCases(): array
    {
        return [
            'TU-01 ordinary tuition without balance' => [4, 0, 1_800_000, 0, 1_800_000],
            'TU-03 deduct balance below base' => [4, 100_000, 1_800_000, 100_000, 1_700_000],
            'TU-04 balance equals base' => [4, 1_800_000, 1_800_000, 1_800_000, 0],
            'TU-05 non-round balance amount' => [3, 123_456, 1_350_000, 123_456, 1_226_544],
            'TU-06 minimum positive balance' => [3, 1, 1_350_000, 1, 1_349_999],
            'TU-07 zero credits and zero balance' => [0, 0, 0, 0, 0],
            'TU-08 balance is base minus one' => [1, 449_999, 450_000, 449_999, 1],
            'TU-09 negative credits are treated as zero' => [-1, 0, 0, 0, 0],
            'TU-10 negative balance is treated as zero' => [4, -1, 1_800_000, 0, 1_800_000],
            'TU-11 both inputs are negative' => [-1, -1, 0, 0, 0],
            'TU-13 larger credit count without additional discount' => [30, 500_000, 13_500_000, 500_000, 13_000_000],
        ];
    }

    #[DataProvider('tuitionCases')]
    public function test_calculate_tuition_matches_expected_values(
        int $credits,
        int $creditBalance,
        int $expectedBase,
        int $expectedBalance,
        int $expectedTotal,
    ): void {
        $result = (new TuitionCalculator)->calculate($credits, $creditBalance);

        $this->assertSame($expectedBase, $result['base']);
        $this->assertSame($expectedBalance, $result['creditBalance']);
        $this->assertSame($expectedTotal, $result['total']);
    }

    public function test_TU02_default_credit_balance_is_zero(): void
    {
        $result = (new TuitionCalculator)->calculate(4);

        $this->assertSame(1_800_000, $result['base']);
        $this->assertSame(0, $result['creditBalance']);
        $this->assertSame(1_800_000, $result['total']);
    }

    public function test_TU12_output_contains_exactly_three_integer_values(): void
    {
        $result = (new TuitionCalculator)->calculate(4, 100_000);

        $this->assertCount(3, $result);
        $this->assertArrayHasKey('base', $result);
        $this->assertArrayHasKey('creditBalance', $result);
        $this->assertArrayHasKey('total', $result);
        $this->assertIsInt($result['base']);
        $this->assertIsInt($result['creditBalance']);
        $this->assertIsInt($result['total']);
    }
}
