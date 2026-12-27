class ProgramItem {
  final String heading;
  final String detail;
  const ProgramItem(this.heading, [this.detail = '']);
  factory ProgramItem.fromJson(Map<String, dynamic> data) => ProgramItem(
    data['heading'] as String? ?? '',
    data['detail'] as String? ?? '',
  );
  Map<String, dynamic> toJson() => {'heading': heading, 'detail': detail};
}

class Program {
  final String id;
  final String title;
  final String type;
  final DateTime date;
  final String time;
  final String location;
  final int? attendance;
  final bool archived;
  final List<ProgramItem> items;
  const Program({
    required this.id,
    required this.title,
    required this.type,
    required this.date,
    this.time = '09:00',
    this.location = '',
    this.attendance,
    this.archived = false,
    this.items = const [],
  });
  factory Program.fromJson(Map<String, dynamic> data) => Program(
    id: data['id'] as String,
    title: data['title'] as String,
    type: data['type'] as String,
    date: DateTime.parse(data['date'] as String),
    time: data['time'] as String? ?? '09:00',
    location: data['location'] as String? ?? '',
    archived: data['archived'] == true,
    attendance: validAttendance(data['attendance'])
        ? data['attendance'] as int?
        : null,
    items: (data['items'] as List<dynamic>? ?? [])
        .map(
          (item) =>
              ProgramItem.fromJson(Map<String, dynamic>.from(item as Map)),
        )
        .toList(),
  );
  Program withArchived(bool value) => Program(
    id: id,
    title: title,
    type: type,
    date: date,
    time: time,
    location: location,
    attendance: attendance,
    items: items,
    archived: value,
  );
  static bool validAttendance(Object? value) =>
      value == null || (value is int && value >= 0 && value <= 999999);
  Map<String, dynamic> toJson() => {
    'id': id,
    'title': title,
    'type': type,
    'date': date.toIso8601String(),
    'time': time,
    'location': location,
    'attendance': attendance,
    'archived': archived,
    'items': items.map((item) => item.toJson()).toList(),
  };
}

const types = [
  'Sacrament Meeting',
  'Fast & Testimony',
  'Ward Activity',
  'Devotional',
  'Custom Program',
  'Baptismal Service',
  'Youth Activity',
  'Relief Society',
  'Elders Quorum',
  'Primary',
  'Fireside',
];
List<ProgramItem> defaultItems(String type) {
  if (type == 'Sacrament Meeting' || type == 'Fast & Testimony') {
    return [
      const ProgramItem('Welcome'),
      const ProgramItem('Announcements'),
      const ProgramItem('Opening hymn'),
      const ProgramItem('Opening prayer'),
      const ProgramItem('Ward business'),
      const ProgramItem('Sacrament hymn'),
      const ProgramItem('Administration of the sacrament'),
      if (type == 'Fast & Testimony')
        const ProgramItem('Testimonies')
      else ...[
        const ProgramItem('Speaker'),
        const ProgramItem('Musical number'),
        const ProgramItem('Speaker'),
      ],
      const ProgramItem('Closing remarks'),
      const ProgramItem('Closing hymn'),
      const ProgramItem('Closing prayer'),
    ];
  }
  return [
    const ProgramItem('Welcome'),
    const ProgramItem('Opening Hymn'),
    const ProgramItem('Opening Prayer'),
    const ProgramItem('Program'),
    const ProgramItem('Closing Prayer'),
  ];
}

class AttendanceSummary {
  final int recorded;
  final int total;
  final int unrecorded;
  const AttendanceSummary(this.recorded, this.total, this.unrecorded);
  factory AttendanceSummary.fromPrograms(List<Program> programs) =>
      AttendanceSummary(
        programs.where((p) => p.attendance != null).length,
        programs.fold(0, (sum, p) => sum + (p.attendance ?? 0)),
        programs.where((p) => p.attendance == null).length,
      );
}
