<?php

namespace Tests\Regression;

use App\Services\ScheduleConflictChecker;
use InvalidArgumentException;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class ScheduleConflictCheckerTest extends TestCase
{
    #[DataProvider('cacTruongHopLichHoc')]
    public function test_kiem_tra_trung_lich_hoc(array $lichDaDangKy, array $lichMoi, bool $mongDoi): void
    {
        $this->assertSame($mongDoi, (new ScheduleConflictChecker())->hasConflict($lichDaDangKy, $lichMoi));
    }

    public static function cacTruongHopLichHoc(): array
    {
        return [
            'tc_sc_01 danh sach da dang ky rong' => [
                [],
                ['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00'],
                false,
            ],
            'tc_sc_02 khac ngay nhung trung khung gio' => [
                [['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00']],
                ['weekday' => 3, 'start_time' => '08:00', 'end_time' => '10:00'],
                false,
            ],
            'tc_sc_03 cung ngay cach xa nhau' => [
                [['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00']],
                ['weekday' => 2, 'start_time' => '13:00', 'end_time' => '15:00'],
                false,
            ],
            'tc_sc_04 tiep giap sau' => [
                [['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00']],
                ['weekday' => 2, 'start_time' => '10:00', 'end_time' => '12:00'],
                false,
            ],
            'tc_sc_05 tiep giap truoc' => [
                [['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00']],
                ['weekday' => 2, 'start_time' => '06:00', 'end_time' => '08:00'],
                false,
            ],
            'tc_sc_06 giao mot phan khung gio' => [
                [['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00']],
                ['weekday' => 2, 'start_time' => '09:00', 'end_time' => '11:00'],
                true,
            ],
            'tc_sc_07 nam hoan toan ben trong lich da dang ky' => [
                [['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00']],
                ['weekday' => 2, 'start_time' => '08:30', 'end_time' => '09:30'],
                true,
            ],
        ];
    }

    #[DataProvider('cacTruongHopThoiGianKhongHopLe')]
    public function test_thoi_gian_khong_hop_le_nem_ngoai_le(array $lichDaDangKy, array $lichMoi): void
    {
        $this->expectException(InvalidArgumentException::class);

        (new ScheduleConflictChecker())->hasConflict($lichDaDangKy, $lichMoi);
    }

    public static function cacTruongHopThoiGianKhongHopLe(): array
    {
        return [
            'tc_sc_08 gio ket thuc bang gio bat dau' => [
                [],
                ['weekday' => 2, 'start_time' => '08:00', 'end_time' => '08:00'],
            ],
            'tc_sc_09 gio ket thuc truoc gio bat dau' => [
                [],
                ['weekday' => 2, 'start_time' => '10:00', 'end_time' => '08:00'],
            ],
            'tc_sc_10 sai mien gia tri gio 25:00' => [
                [],
                ['weekday' => 2, 'start_time' => '25:00', 'end_time' => '26:00'],
            ],
            'tc_sc_11 sai cu phap chuoi 8am' => [
                [],
                ['weekday' => 2, 'start_time' => '8am', 'end_time' => '10am'],
            ],
        ];
    }
}