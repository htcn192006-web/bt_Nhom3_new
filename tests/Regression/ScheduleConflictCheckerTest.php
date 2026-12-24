<?php

namespace Tests\Unit;

use App\Services\ScheduleConflictChecker;
use InvalidArgumentException;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

class ScheduleConflictCheckerTest extends TestCase
{   

    /**
     * Data Provider: Các trường hợp kiểm tra trùng lịch học.
     */
    public static function scheduleCases(): array
    {
        $lichDaDangKy = [
            [
                'weekday' => 2,
                'start_time' => '08:00',
                'end_time' => '10:00',
            ],
        ];

        return [
            // EP: Không trùng lịch
            'TC_SC_01 danh sach da dang ky rong' => [
                [],
                ['weekday' => 2, 'start_time' => '08:00', 'end_time' => '10:00'],
                false,
            ],
            'TC_SC_02 khac ngay nhung trung khung gio' => [
                $lichDaDangKy,
                ['weekday' => 3, 'start_time' => '08:00', 'end_time' => '10:00'],
                false,
            ],
            'TC_SC_03 cung ngay cach xa nhau' => [
                $lichDaDangKy,
                ['weekday' => 2, 'start_time' => '13:00', 'end_time' => '15:00'],
                false,
            ],

            // BVA: Tiếp giáp, không trùng lịch
            'TC_SC_04 tiep giap sau' => [
                $lichDaDangKy,
                ['weekday' => 2, 'start_time' => '10:00', 'end_time' => '12:00'],
                false,
            ],
            'TC_SC_05 tiep giap truoc' => [
                $lichDaDangKy,
                ['weekday' => 2, 'start_time' => '06:00', 'end_time' => '08:00'],
                false,
            ],

            // EP: Có trùng lịch
            'TC_SC_06 giao mot phan khung gio' => [
                $lichDaDangKy,
                ['weekday' => 2, 'start_time' => '09:00', 'end_time' => '11:00'],
                true,
            ],
            'TC_SC_07 nam hoan toan ben trong lich da dang ky' => [
                $lichDaDangKy,
                ['weekday' => 2, 'start_time' => '08:30', 'end_time' => '09:30'],
                true,
            ],

            // BVA: Định dạng HH:mm:ss
            'TC_SC_08 dinh dang co giay tiep giap' => [
                [
                    ['weekday' => 2, 'start_time' => '08:00:00', 'end_time' => '10:00:00'],
                ],
                ['weekday' => 2, 'start_time' => '10:00:00', 'end_time' => '11:30:00'],
                false,
            ],

            'TC_SC_09 dinh dang co giay giao nhau 1 giay' => [
                [
                    ['weekday' => 2, 'start_time' => '08:00:00', 'end_time' => '10:00:01'],
                ],
                ['weekday' => 2, 'start_time' => '10:00:00', 'end_time' => '11:30:00'],
                true,
            ],
        ];
    }

    #[DataProvider('scheduleCases')]
    public function test_kiem_tra_trung_lich_hoc(
        array $lichDaDangKy,
        array $lichMoi,
        bool $mongDoi
    ): void {
        $this->assertSame(
            $mongDoi,
            (new ScheduleConflictChecker)->hasConflict(
                $lichDaDangKy,
                $lichMoi
            )
        );
    }

    /**
     * Data Provider: Các trường hợp thời gian không hợp lệ.
     */
    public static function cacTruongHopThoiGianKhongHopLe(): array
    {
        return [
            'TC_SC_10 gio ket thuc bang gio bat dau' => [
                ['weekday' => 2, 'start_time' => '08:00', 'end_time' => '08:00'],
            ],

            'TC_SC_11 gio ket thuc truoc gio bat dau' => [
                ['weekday' => 2, 'start_time' => '10:00', 'end_time' => '08:00'],
            ],

            'TC_SC_12 sai mien gia tri gio 25:00' => [
                ['weekday' => 2, 'start_time' => '25:00', 'end_time' => '26:00'],
            ],

            'TC_SC_13 sai cu phap chuoi 8am' => [
                ['weekday' => 2, 'start_time' => '8am', 'end_time' => '10am'],
            ],
        ];
    }

    #[DataProvider('cacTruongHopThoiGianKhongHopLe')]
    public function test_thoi_gian_khong_hop_le_nem_ngoai_le(
        array $lichKhongHopLe
    ): void {
        $this->expectException(\InvalidArgumentException::class);
        (new ScheduleConflictChecker)->hasConflict(
            [],
            $lichKhongHopLe
        );
    }
}
