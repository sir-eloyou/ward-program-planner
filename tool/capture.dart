import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ward_program_planner/main.dart';

import '../test/responsive_flow_test.dart' show TestStore;

void main() {
  for (final width in [320, 360, 390, 768]) {
    testWidgets('dashboard $width', (tester) async {
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = Size(width.toDouble(), 780);
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      await tester.runAsync(() async {
        for (final entry in {
          'Lora': 'fonts/lora.ttf',
          'Source Sans 3': 'fonts/source-sans.ttf',
          'MaterialIcons': '../fonts/MaterialIcons-Regular.otf',
        }.entries) {
          final loader = FontLoader(entry.key)
            ..addFont(
              rootBundle.load(
                entry.key == 'MaterialIcons'
                    ? 'fonts/MaterialIcons-Regular.otf'
                    : 'assets/${entry.value}',
              ),
            );
          await loader.load();
        }
      });
      await tester.pumpWidget(WardPlannerApp(store: TestStore()));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Acknowledge'));
      await tester.pumpAndSettle();
      await tester.runAsync(() async {
        await Future<void>.delayed(const Duration(milliseconds: 500));
      });
      await tester.pumpAndSettle();
      await expectLater(
        find.byType(MaterialApp),
        matchesGoldenFile('screens/dashboard-$width.png'),
      );
    });
  }
}
