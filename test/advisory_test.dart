import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ward_program_planner/main.dart';
import 'package:ward_program_planner/model.dart';
import 'package:ward_program_planner/store.dart';

class EmptyPlannerStore implements ProgramStore {
  List<Program> _programs = [];
  @override
  Future<List<Program>> load() async => List.of(_programs);
  @override
  Future<void> save(List<Program> programs) async {
    _programs = List.of(programs);
  }
}

void main() {
  testWidgets(
    'fresh launches require acknowledgement and expose support footer',
    (tester) async {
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
      await tester.tap(find.byTooltip('Settings'));
      await tester.pumpAndSettle();
      final settingsList = find.byType(ListView).first;
      if (find.text(creatorCredit).evaluate().isEmpty) {
        await tester.scrollUntilVisible(
          find.text(creatorCredit),
          150,
          scrollable: find
              .descendant(of: settingsList, matching: find.byType(Scrollable))
              .first,
        );
      }
      await tester.ensureVisible(find.text(creatorCredit));
      await tester.pumpAndSettle();
      expect(find.text(creatorCredit), findsOneWidget);
      expect(find.text(supportContact), findsOneWidget);
      expect(find.text('GitHub repository'), findsOneWidget);
      expect(
        find.byWidgetPredicate(
          (widget) =>
              widget is SelectableText && widget.data == githubRepository,
        ),
        findsOneWidget,
      );
      await tester.pumpWidget(const SizedBox());
      await tester.pumpAndSettle();
      await tester.pumpWidget(WardPlannerApp(store: EmptyPlannerStore()));
      await tester.pumpAndSettle();
      expect(find.text(unofficialAdvisory), findsOneWidget);
    },
  );
}
