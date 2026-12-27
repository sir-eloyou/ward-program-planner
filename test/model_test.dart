import 'package:flutter_test/flutter_test.dart';
import 'package:ward_program_planner/model.dart';

void main() {
  Program p(int? n) => Program(
    id: '1',
    title: 'Sacrament Meeting',
    type: types.first,
    date: DateTime(2026, 12, 27),
    attendance: n,
    items: defaultItems(types.first),
  );
  test('attendance distinguishes zero and unrecorded', () {
    expect(Program.fromJson(p(0).toJson()).attendance, 0);
    expect(Program.fromJson(p(null).toJson()).attendance, isNull);
    expect(Program.fromJson(p(10).toJson()).attendance, 10);
    expect(Program.validAttendance(-1), false);
    expect(Program.validAttendance(1.5), false);
  });
  test('summary excludes missing attendance', () {
    final s = AttendanceSummary.fromPrograms([p(null), p(0), p(10)]);
    expect(s.recorded, 2);
    expect(s.total, 10);
    expect(s.unrecorded, 1);
  });
  test('legacy JSON missing attendance remains unrecorded', () {
    final data = p(10).toJson()..remove('attendance');
    expect(Program.fromJson(data).attendance, isNull);
  });
  test('archive defaults false and preserves attendance', () {
    expect(Program.fromJson(p(10).toJson()).archived, false);
    final archived = p(10).withArchived(true);
    expect(Program.fromJson(archived.toJson()).archived, true);
    expect(archived.attendance, 10);
  });
}
