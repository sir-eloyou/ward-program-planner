import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:ward_program_planner/main.dart' as app;

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();
  if (!const bool.fromEnvironment("ISOLATED_CI")) return;
  testWidgets('launch, save and reopen Sacrament', (tester) async {
    final clock = Stopwatch()..start();
    Future<void> launch() async {
      app.main();
      await tester.pumpAndSettle();
      await tester.tap(find.text('Acknowledge'));
      await tester.pumpAndSettle();
    }

    await launch();
    debugPrint(
      'Linux debug launch including advisory dismissal ${clock.elapsedMilliseconds} ms',
    );
    final tile = find.text('Sacrament Meeting').first;
    await tester.ensureVisible(tile);
    await tester.pumpAndSettle();
    clock.reset();
    await tester.tap(tile);
    await tester.pumpAndSettle();
    debugPrint(
      'Linux debug editor navigation including animation ${clock.elapsedMilliseconds} ms',
    );
    expect(find.text('Program Editor'), findsOneWidget);
    await tester.enterText(
      find.byType(TextFormField).first,
      'CI Sacrament program',
    );
    await tester.tap(find.text('Save'));
    await tester.pumpAndSettle();
    expect(find.text('CI Sacrament program'), findsOneWidget);
    await tester.pumpWidget(const SizedBox());
    await tester.pumpAndSettle();
    await launch();
    expect(find.text('CI Sacrament program'), findsOneWidget);
  });
}
