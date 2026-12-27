<?php

namespace Tests\Regression;

use App\Services\PrerequisiteChecker;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class PrerequisiteCheckerTest extends TestCase
{
    public static function prerequisiteCases(): array
    {
        return [
            'TC01_all_passed' => [[101, 205], [101, 205, 310], true, []],
            'TC02_one_missing' => [[101, 205], [101], false, [205]],
            'TC03_empty_required' => [[], [101, 205], true, []],
            'TC04_multiple_missing' => [[101, 205, 310], [101], false, [205, 310]],
            'TC05_duplicate_required' => [[101, 205, 205], [101], false, [205]],
            'TC06_duplicate_passed' => [[101, 205], [101, 101, 205], true, []],
            'TC07_duplicate_required_but_passed' => [[101, 205, 205], [101, 205], true, []],
        ];
    }

    #[DataProvider('prerequisiteCases')]
    public function test_it_checks_prerequisites(array $required, array $passed, bool $satisfied, array $missing): void
    {
        $checker = new PrerequisiteChecker;

        $this->assertSame($satisfied, $checker->isSatisfied($required, $passed));
        $this->assertSame($missing, $checker->missingCourseIds($required, $passed));
    }
}