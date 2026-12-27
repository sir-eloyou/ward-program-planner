import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ward_program_planner/main.dart';
import 'package:ward_program_planner/model.dart';
import 'package:ward_program_planner/store.dart';

class EmptyPlannerStore extends PlannerStore {
  @override Future<List<Program>> load() async => [];
  @override Future<void> save(List<Program> programs) async {}
}

void main() {
  testWidgets('fresh launches require acknowledgement and expose support footer', (tester) async {
    await tester.pumpWidget(WardPlannerApp(store: EmptyPlannerStore()));
    await tester.pumpAndSettle();
    expect(find.text(unofficialAdvisory), findsOneWidget);
    expect(find.text('Acknowledge'), findsOneWidget);
    await tester.tapAt(const Offset(3, 3));
    await tester.pumpAndSettle();
    expect(find.text(unofficialAdvisory), findsOneWidget);
    await tester.tap(find.text('Acknowledge'));
    await tester.pumpAndSettle();
    expect(find.text(unofficialAdvisory), findsNothing);
    await tester.tap(find.text('Settings'));
    await tester.pumpAndSettle();
    await tester.scrollUntilVisible(find.text(creatorCredit), 150, scrollable: find.descendant(of: find.byType(ListView).first, matching: find.byType(Scrollable)).first);
    expect(find.text(creatorCredit), findsOneWidget);
    expect(find.byWidgetPredicate((widget) => widget is SelectableText && widget.data == supportContact), findsOneWidget);
    await tester.pumpWidget(const SizedBox());
    await tester.pumpAndSettle();
    await tester.pumpWidget(WardPlannerApp(store: EmptyPlannerStore()));
    await tester.pumpAndSettle();
    expect(find.text(unofficialAdvisory), findsOneWidget);
  });
}
