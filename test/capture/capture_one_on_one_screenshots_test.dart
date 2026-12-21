import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:theme_dice/l10n/app_localizations.dart';
import 'package:theme_dice/pages/one_on_one_session_page.dart';

/// Marketing capture: 1on1 format picker (ja/en × iPhone/iPad sizes).
///
/// Run:
///   flutter test test/capture/capture_one_on_one_screenshots_test.dart
const _outRoot = 'store_assets/screenshots';

Widget _app({
  required Locale locale,
  required Size logicalSize,
  required Widget child,
}) {
  return MediaQuery(
    data: MediaQueryData(
      size: logicalSize,
      padding: const EdgeInsets.only(top: 47, bottom: 34),
      devicePixelRatio: 1,
    ),
    child: MaterialApp(
      debugShowCheckedModeBanner: false,
      locale: locale,
      localizationsDelegates: const [
        AppLocalizations.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      supportedLocales: AppLocalizations.supportedLocales,
      home: child,
    ),
  );
}

Future<void> _pumpLoaded(WidgetTester tester) async {
  // Avoid pumpAndSettle — play UI may have ongoing animations.
  await tester.pump();
  await tester.pump(const Duration(seconds: 3));
  await tester.pump(const Duration(milliseconds: 500));
}

Future<void> _savePng(WidgetTester tester, String path, {required int w, required int h}) async {
  final boundary = tester.renderObject(
    find.byKey(const ValueKey('oo1-capture')),
  ) as RenderRepaintBoundary;
  final image = await boundary.toImage(pixelRatio: 1);
  expect(image.width, w);
  expect(image.height, h);
  final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
  final file = File(path);
  await file.parent.create(recursive: true);
  await file.writeAsBytes(bytes!.buffer.asUint8List(), flush: true);
  // ignore: avoid_print
  print('Wrote $path (${file.lengthSync()} bytes)');
}

Future<void> _capture({
  required WidgetTester tester,
  required Locale locale,
  required int width,
  required int height,
  required String relativePath,
}) async {
  final logical = Size(width.toDouble(), height.toDouble());
  await tester.binding.setSurfaceSize(logical);
  addTearDown(() => tester.binding.setSurfaceSize(null));
  tester.view.physicalSize = logical;
  tester.view.devicePixelRatio = 1.0;
  addTearDown(tester.view.resetPhysicalSize);
  addTearDown(tester.view.resetDevicePixelRatio);

  await tester.pumpWidget(
    _app(
      locale: locale,
      logicalSize: logical,
      child: RepaintBoundary(
        key: const ValueKey('oo1-capture'),
        child: const OneOnOneSessionPage(),
      ),
    ),
  );
  await _pumpLoaded(tester);

  // Sanity: format picker is visible
  if (locale.languageCode == 'ja') {
    expect(find.text('今日の1on1の型'), findsOneWidget);
  } else {
    expect(find.text("Today's 1-on-1 format"), findsOneWidget);
  }

  await _savePng(tester, '$_outRoot/$relativePath', w: width, h: height);
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  // Manual marketing capture only — large toImage can hang in CI.
  testWidgets('capture 1on1 iPhone ja/en', skip: true, (tester) async {
    // Match existing 6.5inch captures (~1170×2532)
    await _capture(
      tester: tester,
      locale: const Locale('ja'),
      width: 1170,
      height: 2532,
      relativePath: 'ios/6.5inch/ja/07_one_on_one.png',
    );
    await _capture(
      tester: tester,
      locale: const Locale('en'),
      width: 1170,
      height: 2532,
      relativePath: 'ios/6.5inch/en/07_one_on_one.png',
    );
  });

  testWidgets('capture 1on1 iPad ja/en', skip: true, (tester) async {
    await _capture(
      tester: tester,
      locale: const Locale('ja'),
      width: 2048,
      height: 2732,
      relativePath: 'ios/ipad-13inch/ja/07_one_on_one.png',
    );
    await _capture(
      tester: tester,
      locale: const Locale('en'),
      width: 2048,
      height: 2732,
      relativePath: 'ios/ipad-13inch/en/07_one_on_one.png',
    );
  });
}
