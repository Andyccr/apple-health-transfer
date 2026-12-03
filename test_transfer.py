import tempfile, unittest, csv
from pathlib import Path
from convert import run, crc
class TransferTest(unittest.TestCase):
    def test_pipeline(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'input'; src.mkdir(); out=Path(d)/'output'
            (src/'导出.xml').write_text('''<HealthData><Record type="HKQuantityTypeIdentifierStepCount" sourceName="Watch" unit="count" value="52" startDate="2021-02-26 10:00:00 +0000" endDate="2021-02-26 10:01:00 +0000"/><Record type="HKQuantityTypeIdentifierHeartRate" sourceName="Watch" unit="count/min" value="80" startDate="2021-02-26 10:00:30 +0000" endDate="2021-02-26 10:00:30 +0000"/><Workout workoutActivityType="HKWorkoutActivityTypeWalking" duration="1" durationUnit="min" sourceName="Watch" startDate="2021-02-26 10:00:00 +0000" endDate="2021-02-26 10:01:00 +0000"/></HealthData>''',encoding='utf-8')
            run(src,out)
            with (out/'fitbit_import'/'TEST_Activities.csv').open() as f:
                rows=list(csv.reader(f)); self.assertEqual(rows[2][2],'52')
            self.assertTrue((out/'health_csv'/'manifest.json').exists())
            self.assertTrue((out/'archive'/'original'/'导出.xml').exists())
            for folder in ('fit','wellness'):
                files=list((out/folder).glob('*.fit')); self.assertEqual(len(files),1)
                self.assertEqual(crc(files[0].read_bytes()),0)
            self.assertEqual(len(list((out/'tcx').glob('*.tcx'))),1)
if __name__=='__main__': unittest.main()
