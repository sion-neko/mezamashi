import { useEffect, useRef, useState } from 'react';
import { Animated, Easing, Pressable, StyleSheet, Text, View } from 'react-native';
import { StatusBar } from 'expo-status-bar';
import { colors, radius } from './theme';

const WEEKDAYS = ['日', '月', '火', '水', '木', '金', '土'];

function formatDate(d: Date): string {
  return `${d.getMonth() + 1}月${d.getDate()}日（${WEEKDAYS[d.getDay()]}）`;
}

function formatClock(d: Date): string {
  return `${d.getHours()}:${String(d.getMinutes()).padStart(2, '0')}`;
}

/**
 * 止めきったあとの画面。鳴動画面の朝日がそのまま昇り、オレンジの空が青い朝の空に明けていく。
 * 速い切り替えだと何が起きたか分からないので、全体で3秒ほどかけてゆっくり見せる。
 */
export function WakeScreen({ wokeAt, onClose }: { wokeAt: Date; onClose: () => void }) {
  const sky = useRef(new Animated.Value(0)).current;
  const rise = useRef(new Animated.Value(0)).current;
  const greet = useRef(new Animated.Value(0)).current;
  const detail = useRef(new Animated.Value(0)).current;
  const button = useRef(new Animated.Value(0)).current;
  // 閉じるときに上から重ねる夜空色の幕。明るい朝の空から紺の画面へ一瞬で切り替わるとちらつくので、暗転させてから閉じる
  const veil = useRef(new Animated.Value(0)).current;
  const [closing, setClosing] = useState(false);

  const handleClose = () => {
    if (closing) return;
    setClosing(true);
    Animated.timing(veil, {
      toValue: 1,
      duration: 450,
      easing: Easing.inOut(Easing.quad),
      useNativeDriver: true,
    }).start(() => onClose());
  };

  useEffect(() => {
    const ease = Easing.inOut(Easing.cubic);
    const anim = Animated.parallel([
      // 背景色はネイティブドライバで動かせない
      Animated.timing(sky, { toValue: 1, duration: 1800, easing: ease, useNativeDriver: false }),
      Animated.timing(rise, { toValue: 1, duration: 1800, easing: ease, useNativeDriver: true }),
      Animated.sequence([
        Animated.delay(1000),
        Animated.timing(greet, { toValue: 1, duration: 800, easing: Easing.out(Easing.cubic), useNativeDriver: true }),
      ]),
      Animated.sequence([
        Animated.delay(1600),
        Animated.timing(detail, { toValue: 1, duration: 700, easing: Easing.out(Easing.cubic), useNativeDriver: true }),
      ]),
      Animated.sequence([
        Animated.delay(2600),
        Animated.timing(button, { toValue: 1, duration: 600, easing: Easing.out(Easing.quad), useNativeDriver: true }),
      ]),
    ]);
    anim.start();
    return () => anim.stop();
  }, [sky, rise, greet, detail, button]);

  const backgroundColor = sky.interpolate({
    inputRange: [0, 1],
    outputRange: [colors.sunrise, colors.morningSky],
  });
  // 鳴動画面の朝日と同じ位置・大きさから始めて、上へ昇りながら少し小さくなる
  const sunTranslate = rise.interpolate({ inputRange: [0, 1], outputRange: [0, -150] });
  const sunScale = rise.interpolate({ inputRange: [0, 1], outputRange: [1, 0.8] });
  // 昇るにつれて外側の光の輪が広がり、薄くなる
  const haloScale = rise.interpolate({ inputRange: [0, 1], outputRange: [1, 1.6] });
  const haloOpacity = rise.interpolate({ inputRange: [0, 1], outputRange: [0.25, 0.4] });

  const fadeUp = (v: Animated.Value) => ({
    opacity: v,
    transform: [{ translateY: v.interpolate({ inputRange: [0, 1], outputRange: [16, 0] }) }],
  });

  return (
    <Animated.View style={[styles.screen, { backgroundColor }]}>
      <StatusBar style={closing ? 'light' : 'dark'} animated />
      <Animated.View
        style={[styles.sunWrap, { transform: [{ translateY: sunTranslate }, { scale: sunScale }] }]}
        pointerEvents="none"
      >
        <Animated.View
          style={[styles.sunHalo, { opacity: haloOpacity, transform: [{ scale: haloScale }] }]}
        />
        <View style={styles.sunRing} />
        <View style={styles.sunCore} />
      </Animated.View>

      <View style={styles.textBlock}>
        <Animated.Text style={[styles.greet, fadeUp(greet)]}>おはよう！</Animated.Text>
        <Animated.View style={[styles.detail, fadeUp(detail)]}>
          <Text style={styles.date}>{formatDate(wokeAt)}</Text>
          <Text style={styles.woke}>{formatClock(wokeAt)} 起床</Text>
        </Animated.View>
      </View>

      <Animated.View style={[styles.buttonWrap, { opacity: button }]}>
        <Pressable
          style={({ pressed }) => [styles.button, pressed && styles.pressed]}
          onPress={handleClose}
          disabled={closing}
          accessibilityRole="button"
        >
          <Text style={styles.buttonText}>とじる</Text>
        </Pressable>
      </Animated.View>

      <Animated.View style={[styles.veil, { opacity: veil }]} pointerEvents="none" />
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    padding: 24,
    overflow: 'hidden',
  },
  // 鳴動画面の朝日と同じ大きさ。画面中央より少し上に置いて、そこから昇らせる
  sunWrap: {
    position: 'absolute',
    top: '50%',
    marginTop: -200,
    width: 200,
    height: 200,
    alignItems: 'center',
    justifyContent: 'center',
  },
  sunHalo: {
    position: 'absolute',
    width: 200,
    height: 200,
    borderRadius: 100,
    backgroundColor: colors.sunriseCore,
  },
  sunRing: {
    position: 'absolute',
    width: 148,
    height: 148,
    borderRadius: 74,
    backgroundColor: colors.sunriseCore,
    opacity: 0.45,
  },
  sunCore: {
    width: 96,
    height: 96,
    borderRadius: 48,
    backgroundColor: colors.sunriseCore,
  },
  textBlock: {
    alignItems: 'center',
    gap: 18,
    marginTop: 120,
  },
  greet: {
    color: colors.morningInk,
    fontSize: 40,
    fontWeight: '700',
    letterSpacing: 2,
  },
  detail: {
    alignItems: 'center',
    gap: 6,
  },
  date: {
    color: colors.morningInk,
    fontSize: 18,
    letterSpacing: 1,
  },
  woke: {
    color: colors.morningSub,
    fontSize: 15,
    letterSpacing: 1,
    fontVariant: ['tabular-nums'],
  },
  veil: {
    ...StyleSheet.absoluteFill,
    backgroundColor: colors.night,
  },
  buttonWrap: {
    position: 'absolute',
    bottom: 64,
    width: '100%',
    alignItems: 'center',
  },
  // セットボタンと同じはちみつ色。夜にセットして朝に閉じる、の対にする
  button: {
    width: '100%',
    maxWidth: 320,
    alignItems: 'center',
    backgroundColor: colors.honey,
    paddingVertical: 18,
    borderRadius: radius.pill,
    // 同じ色相を濃くした厚みで、押すと沈むボタンにする
    borderBottomWidth: 4,
    borderBottomColor: '#D98E2B',
  },
  pressed: {
    transform: [{ translateY: 2 }],
    borderBottomWidth: 2,
  },
  buttonText: {
    color: colors.night,
    fontSize: 19,
    fontWeight: '700',
    letterSpacing: 4,
  },
});
