import { useEffect, useRef, useState } from 'react';
import { Animated, Easing, Pressable, StyleSheet, Text, View } from 'react-native';
import { HOLD_TO_STOP_MS } from './alarm';
import { colors, radius, softShadow } from './theme';

type Props = {
  /** 指を置いた瞬間。ここで音を止める */
  onHoldStart: () => void;
  /** 止めきる前に指が離れた。ここでまた鳴らす（指が離れる＝寝落ちとみなす） */
  onHoldCancel: () => void;
  /** HOLD_TO_STOP_MS のあいだ押し続けた */
  onComplete: () => void;
};

/**
 * 長押しで止めるボタン。
 * 押している間は音が止まり、ボタンの面が左から朝日の色で満ちていく。
 * 満ちる前に指を離すとまた鳴る。二度寝の逃げ道をなくすための仕組み。
 */
export function HoldToStop({ onHoldStart, onHoldCancel, onComplete }: Props) {
  const progress = useRef(new Animated.Value(0)).current;
  const [holdStart, setHoldStart] = useState<number | null>(null);
  const [now, setNow] = useState(Date.now());
  // 満ちきったあとの指離れで、また鳴らしてしまわないための印
  const completedRef = useRef(false);

  // 残り秒数の表示を更新する（押している間だけ）
  useEffect(() => {
    if (holdStart === null) return;
    const id = setInterval(() => setNow(Date.now()), 200);
    return () => clearInterval(id);
  }, [holdStart]);

  const handlePressIn = () => {
    if (completedRef.current) return;
    onHoldStart();
    const start = Date.now();
    setHoldStart(start);
    setNow(start);
    progress.stopAnimation();
    progress.setValue(0);
    Animated.timing(progress, {
      toValue: 1,
      duration: HOLD_TO_STOP_MS,
      easing: Easing.linear,
      useNativeDriver: true,
    }).start(({ finished }) => {
      if (!finished) return;
      completedRef.current = true;
      setHoldStart(null);
      onComplete();
    });
  };

  const handlePressOut = () => {
    if (completedRef.current) return;
    progress.stopAnimation();
    // 一気に消すと何が起きたか分かりにくいので、少し時間をかけて戻す
    Animated.timing(progress, {
      toValue: 0,
      duration: 500,
      easing: Easing.out(Easing.quad),
      useNativeDriver: true,
    }).start();
    setHoldStart(null);
    onHoldCancel();
  };

  const remainSec =
    holdStart === null
      ? Math.round(HOLD_TO_STOP_MS / 1000)
      : Math.max(0, Math.ceil((HOLD_TO_STOP_MS - (now - holdStart)) / 1000));

  return (
    <View style={styles.wrap}>
      {/* 影は外側の面に付け、内側は満ちていく色をはみ出させないよう切り取る */}
      <View style={styles.shadow}>
        <Pressable
          style={({ pressed }) => [styles.button, pressed && styles.pressed]}
          onPressIn={handlePressIn}
          onPressOut={handlePressOut}
          // 押し続けている間に指が少しずれても押しっぱなしとして扱う
          pressRetentionOffset={{ top: 160, bottom: 160, left: 160, right: 160 }}
          hitSlop={16}
          accessibilityRole="button"
          accessibilityLabel="ストップ"
          accessibilityHint={`${Math.round(HOLD_TO_STOP_MS / 1000)}秒押し続けると止まります`}
        >
          <Animated.View
            pointerEvents="none"
            style={[styles.fill, { transform: [{ scaleX: progress }] }]}
          />
          <Text style={styles.label}>ストップ</Text>
        </Pressable>
      </View>
      <Text style={styles.hint}>
        {holdStart === null ? `${remainSec}秒長押し` : `あと${remainSec}秒`}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: {
    alignItems: 'center',
    gap: 14,
  },
  shadow: {
    borderRadius: radius.pill,
    ...softShadow,
    shadowColor: '#8A4A18',
    shadowOpacity: 0.25,
  },
  button: {
    backgroundColor: colors.paper,
    paddingVertical: 20,
    paddingHorizontal: 72,
    borderRadius: radius.pill,
    overflow: 'hidden',
    alignItems: 'center',
    justifyContent: 'center',
  },
  pressed: {
    transform: [{ scale: 0.98 }],
  },
  // 左端を起点に横へ伸ばして、押している時間を面の満ち具合で見せる
  fill: {
    ...StyleSheet.absoluteFill,
    backgroundColor: colors.holdFill,
    transformOrigin: 'left',
  },
  label: {
    color: colors.sunriseDeep,
    fontSize: 22,
    fontWeight: '800',
    letterSpacing: 3,
  },
  hint: {
    color: colors.sunriseInk,
    fontSize: 15,
    letterSpacing: 1,
    opacity: 0.8,
    fontVariant: ['tabular-nums'],
  },
});
