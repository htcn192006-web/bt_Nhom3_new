<?php

namespace Tests\Integration;

use App\Services\InstallmentCalculator;
use App\Services\InvoiceQuotationService;
use App\Services\TuitionCalculator;
use InvalidArgumentException;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class InvoiceQuotationServiceTest extends TestCase
{
    public static function quotationCases(): array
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
            '150000 balance is applied without rounding' => [
                4, 150_000, 3, [
                    'base' => 1_800_000,
                    'creditBalance' => 150_000,
                    'total' => 1_650_000,
                    'installments' => [550_000, 550_000, 550_000],
                ],
            ],
            'negative credits are normalized to zero' => [
                -1, 0, 3, [
                    'base' => 0,
                    'creditBalance' => 0,
                    'total' => 0,
                    'installments' => [0, 0, 0],
                ],
            ],
            'zero tuition can be split into multiple installments' => [
                0, 0, 3, [
                    'base' => 0,
                    'creditBalance' => 0,
                    'total' => 0,
                    'installments' => [0, 0, 0],
                ],
            ],
            'negative balance is normalized to zero' => [
                4, -1, 3, [
                    'base' => 1_800_000,
                    'creditBalance' => 0,
                    'total' => 1_800_000,
                    'installments' => [600_000, 600_000, 600_000],
                ],
            ],
            'twelve installments are accepted' => [
                4, 100_000, 12, [
                    'base' => 1_800_000,
                    'creditBalance' => 100_000,
                    'total' => 1_700_000,
                    'installments' => [
                        141_667, 141_667, 141_667, 141_667,
                        141_667, 141_667, 141_667, 141_667,
                        141_666, 141_666, 141_666, 141_666,
                    ],
                ],
            ],
            'balance above the tuition base results in zero total' => [
                4, 2_000_000, 3, [
                    'base' => 1_800_000,
                    'creditBalance' => 2_000_000,
                    'total' => 0,
                    'installments' => [0, 0, 0],
                ],
            ],
        ];
    }

    #[DataProvider('quotationCases')]
    public function test_quote_returns_the_expected_tuition_and_installments(
        int $credits,
        int $creditBalance,
        int $numberOfInstallments,
        array $expected,
    ): void {
        $actual = (new InvoiceQuotationService(
            new TuitionCalculator,
            new InstallmentCalculator,
        ))->quote($credits, $creditBalance, $numberOfInstallments);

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
    public function test_quote_rejects_invalid_installment_counts(int $numberOfInstallments): void
    {
        $this->expectException(InvalidArgumentException::class);

        (new InvoiceQuotationService(
            new TuitionCalculator,
            new InstallmentCalculator,
        ))->quote(4, 100_000, $numberOfInstallments);
    }
}
