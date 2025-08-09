import time

from infrastructure.idgen.interface import IDGen


class Snowflake(IDGen):
    def __init__(self, machine_id):
        self.machine_id = machine_id  # 10位机器ID
        self.sequence = 0  # 12 位序列号
        self.last_timestamp = -1
        self.epoch = 1288834974657  # 起始时间戳

    def _time_gen(self) -> int:
        return int(time.time() * 1000) - self.epoch

    def generate_id(self) -> int:
        try:
            timestamp = self._time_gen()
            if timestamp < self.last_timestamp:
                raise Exception("时钟回退，无法生成 ID")
            if timestamp == self.last_timestamp:
                self.sequence = (self.sequence + 1) & 0xFFF
                if self.sequence == 0:
                    timestamp = self._wait_next_millis(self.last_timestamp)
            else:
                self.sequence = 0
            self.last_timestamp = timestamp
            return (timestamp << 22) | (self.machine_id << 12) | self.sequence
        except Exception as e:
            raise Exception(f"生成ID时发生错误: {str(e)}")

    def _wait_next_millis(self, last_timestamp) -> int:
        timestamp = self._time_gen()
        while timestamp <= last_timestamp:
            timestamp = self._time_gen()
        return timestamp
