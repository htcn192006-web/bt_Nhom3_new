<?php

namespace App\Services;

use InvalidArgumentException;

class ScheduleConflictChecker
{
    /**
     * @param array<int, array{weekday: int, start_time: string, end_time: string}> $registeredSlots
     * @param array{weekday: int, start_time: string, end_time: string} $candidate
     */
    public function hasConflict(array $registeredSlots, array $candidate): bool
    {
        $candidateStart = $this->toSeconds($candidate['start_time']);
        $candidateEnd = $this->toSeconds($candidate['end_time']);
        if ($candidateEnd <= $candidateStart) {
            throw new InvalidArgumentException('Thời gian kết thúc phải sau thời gian bắt đầu.');
        }

        foreach ($registeredSlots as $slot) {
            if ((int) $slot['weekday'] !== (int) $candidate['weekday']) {
                continue;
            }

            $slotStart = $this->toSeconds($slot['start_time']);
            $slotEnd = $this->toSeconds($slot['end_time']);
            if ($slotEnd <= $slotStart) {
                throw new InvalidArgumentException('Lịch học hiện có chứa khoảng thời gian không hợp lệ.');
            }

            if ($slotStart < $candidateEnd && $slotEnd > $candidateStart) {
                return true;
            }
        }

        return false;
    }

    private function toSeconds(string $time): int
    {
        if (! preg_match('/^(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?$/', $time)) {
            throw new InvalidArgumentException("Thời gian không hợp lệ: {$time}");
        }

        $parts = array_map('intval', explode(':', $time));
        $hour = $parts[0];
        $minute = $parts[1];
        $second = $parts[2] ?? 0;

        return $hour * 3600 + $minute * 60 + $second;
    }
}