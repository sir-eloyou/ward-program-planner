import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ward_program_planner/main.dart';
import 'package:ward_program_planner/model.dart';
import 'package:ward_program_planner/store.dart';

class TestStore implements ProgramStore {
  List<Program> values = [];
  @override
  Future<List<Program>> load() async => List.of(values);
  @override
  Future<void> save(List<Program> programs) async {
    values = List.of(programs);
  }
}

Finder field(String label) => find.byWidgetPredicate(
  (widget) => widget is TextField && widget.decoration?.labelText == label,
);

Future<void> visible(WidgetTester tester, Finder target) async {
  final scrollable = find
      .descendant(
        of: find.byType(ListView).first,
        matching: find.byType(Scrollable),
      )
      .first;
  if (target.evaluate().isEmpty) {
    await tester.scrollUntilVisible(target, 160, scrollable: scrollable);
  }
  await tester.ensureVisible(target.first);
  await tester.pumpAndSettle();
}

void main() {
  for (final width in [320.0, 360.0, 390.0, 768.0]) {
    testWidgets(
      'Sacrament quick start, editor and program rows at ${width.toInt()} px',
      (tester) async {
        tester.view.devicePixelRatio = 1;
        tester.view.physicalSize = Size(width, 780);
        addTearDown(tester.view.resetPhysicalSize);
        addTearDown(tester.view.resetDevicePixelRatio);
        final store = TestStore();
        // Include existing data to exercise program list layout, long labels and date chips.
        store.values = [
          Program(
            id: 'existing',
            title: 'Sacrament meeting with exceptionally long bilingual program title',
            type: types.first,
            date: DateTime.now(),
            time: '09:00',
            location: 'Del Gallego Branch — visiting leaders and families',
            attendance: 10,
            items: defaultItems(types.first),
          ),
        ];
        await tester.pumpWidget(WardPlannerApp(store: store));
        await tester.pumpAndSettle();
        await tester.tap(find.text('Acknowledge'));
        await tester.pumpAndSettle();
        expect(tester.takeException(), isNull);
        expect(find.text('Ward Planner'), findsOneWidget);
        await visible(tester, find.text('Sacrament Meeting'));
        await tester.tap(find.text('Sacrament Meeting').first);
        await tester.pumpAndSettle();
        expect(find.text('Program Editor'), findsOneWidget);
        expect(
          tester.takeException(),
          isNull,
          reason:
              'Quick-start route must not produce a red assertion or overflow',
        );
        // Verify actual input and dialog lifecycle (not just successful navigation).
        await visible(tester, field('Number attended'));
        await tester.enterText(field('Number attended'), '20');
        await tester.testTextInput.receiveAction(TextInputAction.done);
        await tester.pumpAndSettle();
        final add = find.text('Add item');
        await visible(tester, add);
        await tester.tap(add);
        await tester.pumpAndSettle();
        await tester.enterText(field('Item title'), 'Special music');
        await tester.tap(find.text('Save').last);
        await tester.pumpAndSettle();
        expect(
          tester.takeException(),
          isNull,
          reason: 'Dialog controllers must outlive route transition',
        );
        await tester.tap(find.text('Save').first);
        await tester.pumpAndSettle();
        expect(tester.takeException(), isNull);
        expect(store.values.length, 2);
        expect(store.values.last.attendance, 20);
        expect(store.values.last.items.last.heading, 'Special music');
        await visible(tester, find.text('20 attended'));
        expect(find.text('20 attended'), findsOneWidget);
        await tester.tap(find.text('Templates').first);
        await tester.pumpAndSettle();
        expect(tester.takeException(), isNull);
        await tester.tap(find.byTooltip('Settings'));
        await tester.pumpAndSettle();
        expect(tester.takeException(), isNull);
      },
    );
  }
}
