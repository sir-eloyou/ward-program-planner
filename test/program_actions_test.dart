import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ward_program_planner/main.dart';
import 'package:ward_program_planner/model.dart';

import 'responsive_flow_test.dart' show TestStore, field, visible;

void main() {
  testWidgets(
    'reopen, preview, conduct, duplicate, archive, restore, filter and cancel delete',
    (tester) async {
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = const Size(390, 780);
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      final store = TestStore()
        ..values = [
          Program(
            id: 'original',
            title: 'Sunday meeting',
            type: types.first,
            date: DateTime.now(),
            attendance: 14,
            items: defaultItems(types.first),
          ),
        ];
      Future<void> tap(Finder target) async {
        await tester.ensureVisible(target.first);
        await tester.pumpAndSettle();
        await tester.tap(target.first);
        await tester.pumpAndSettle();
        expect(tester.takeException(), isNull);
      }

      await tester.pumpWidget(WardPlannerApp(store: store));
      await tester.pumpAndSettle();
      await tap(find.text('Acknowledge'));
      await tap(find.text('Programs'));
      await tap(find.text('Calendar'));
      await tap(find.text('OK'));
      expect(find.text('Sunday meeting'), findsOneWidget);
      await tap(find.byIcon(Icons.description_outlined));
      expect(find.text('Agenda'), findsOneWidget);
      expect(find.text('Administration of the sacrament'), findsOneWidget);
      await tester.pageBack();
      await tester.pumpAndSettle();
      await tap(find.text('Conduct'));
      expect(find.text('Conduct program'), findsOneWidget);
      await tester.pageBack();
      await tester.pumpAndSettle();
      final menu = find.byTooltip('Program menu');
      await tap(menu);
      await tap(find.text('Archive'));
      expect(store.values.single.archived, isTrue);
      await tap(find.text('Archived'));
      await tap(menu);
      await tap(find.text('Restore'));
      await tap(find.text('Upcoming'));
      await tap(menu);
      await tap(find.text('Delete'));
      await tap(find.text('Cancel'));
      expect(store.values.single.attendance, 14);
      await tap(menu);
      await tap(find.text('Duplicate'));
      await visible(tester, field('Number attended'));
      expect(
        tester.widget<TextField>(field('Number attended')).controller!.text,
        isEmpty,
      );
      await tester.enterText(field('Number attended'), '0');
      await tap(find.text('Save'));
      expect(store.values.map((p) => p.attendance), [14, 0]);
      expect(store.values.last.id, isNot('original'));
      expect(store.values.last.items.length, store.values.first.items.length);
    },
  );
}
