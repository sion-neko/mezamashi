import AsyncStorage from '@react-native-async-storage/async-storage';
import { isRunningInExpoGo } from 'expo';
import { Platform } from 'react-native';
import * as Notifications from 'expo-notifications';

// iOSのローカル通知は同時予約64件が上限のため、60件に抑える
export const BURST_COUNT = 60;
// 音源長(3.99秒)より短いため、通知音は2重に重なる。畳みかけて鳴らすための意図的な設定
export const BURST_INTERVAL_MS = 2000;
export const BURST_DURATION_MS = BURST_COUNT * BURST_INTERVAL_MS;
/** 鳴動を止めるのに押し続ける時間。押している間は音が止まり、離すとまた鳴る */
export const HOLD_TO_STOP_MS = 10_000;

const STORAGE_KEY = 'alarm';
const SILENT_NOTICE_KEY = 'silentNoticeHidden';
// Expo Go は config plugin の sounds を取り込まないため、独自音を指定すると通知ごとにエラーになる。
// Expo Go では標準の通知音にする（開発ビルド・本番では独自音）
const ALARM_SOUND = isRunningInExpoGo() ? 'default' : 'mixkit-uplifting-flute-notification-2317.wav';
const ANDROID_CHANNEL_ID = 'alarm';

export type Alarm = {
  hour: number;
  minute: number;
  repeatDaily: boolean;
  /** 次に鳴る時刻 (ISO文字列) */
  nextFire: string;
};

export type AlarmPhase = 'idle' | 'armed' | 'ringing' | 'expired';

export async function loadAlarm(): Promise<Alarm | null> {
  const raw = await AsyncStorage.getItem(STORAGE_KEY);
  return raw ? (JSON.parse(raw) as Alarm) : null;
}

export async function saveAlarm(alarm: Alarm): Promise<void> {
  await AsyncStorage.setItem(STORAGE_KEY, JSON.stringify(alarm));
}

export async function clearAlarm(): Promise<void> {
  await AsyncStorage.removeItem(STORAGE_KEY);
}

/** マナーモードの注意書きを「今後表示しない」にしてあるか */
export async function isSilentNoticeHidden(): Promise<boolean> {
  return (await AsyncStorage.getItem(SILENT_NOTICE_KEY)) === '1';
}

export async function hideSilentNotice(): Promise<void> {
  await AsyncStorage.setItem(SILENT_NOTICE_KEY, '1');
}

/** 現在時刻から見て次に hour:minute が来る日時を返す */
export function computeNextFire(hour: number, minute: number, from = new Date()): Date {
  const d = new Date(from);
  d.setHours(hour, minute, 0, 0);
  if (d.getTime() <= from.getTime()) {
    d.setDate(d.getDate() + 1);
  }
  return d;
}

export function formatTime(hour: number, minute: number): string {
  return `${String(hour).padStart(2, '0')}:${String(minute).padStart(2, '0')}`;
}

export function getPhase(alarm: Alarm | null, now = new Date()): AlarmPhase {
  if (!alarm) return 'idle';
  const fire = new Date(alarm.nextFire).getTime();
  if (now.getTime() < fire) return 'armed';
  if (now.getTime() < fire + BURST_DURATION_MS) return 'ringing';
  return 'expired';
}

/** Android 8+ ではチャンネル単位でしか通知音を指定できないため、事前に用意しておく */
async function ensureAndroidChannel(): Promise<void> {
  if (Platform.OS !== 'android') return;
  await Notifications.setNotificationChannelAsync(ANDROID_CHANNEL_ID, {
    name: '目覚ましアラーム',
    importance: Notifications.AndroidImportance.MAX,
    // チャンネルの sound は「ファイル名」か null(無音)。標準音にしたいときは指定しない
    ...(ALARM_SOUND === 'default' ? {} : { sound: ALARM_SOUND }),
  });
}

/**
 * 予約済みの通知をすべて取り消す。一括取り消しに加えて1件ずつも取り消し、
 * 取り残しがあれば開発中だけログに出す（アプリを開いたあとも通知音が鳴る件の切り分け用）。
 */
export async function cancelScheduled(reason: string): Promise<void> {
  const before = await Notifications.getAllScheduledNotificationsAsync();
  await Notifications.cancelAllScheduledNotificationsAsync();
  await Promise.all(
    before.map((n) => Notifications.cancelScheduledNotificationAsync(n.identifier))
  );
  if (__DEV__) {
    const after = await Notifications.getAllScheduledNotificationsAsync();
    console.log(`[alarm] cancel(${reason}): ${before.length}件 → 残り${after.length}件`);
  }
}

/**
 * 既存予約をすべて消してから、fire時刻を起点に2秒間隔のバーストを予約する。
 * 通知が許可されていない場合は何も予約しない（アラーム自体はアプリ内で成立する）。
 */
export async function scheduleBurst(fire: Date, hour: number, minute: number): Promise<void> {
  await cancelScheduled('reschedule');
  const { granted } = await Notifications.getPermissionsAsync();
  if (!granted) return;
  await ensureAndroidChannel();
  const label = formatTime(hour, minute);
  // 1件ずつ待つと60件ぶんの往復で遅くなるので、まとめて投げる（順番は日時で決まるので崩れない）
  const jobs = Array.from({ length: BURST_COUNT }, (_, i) =>
    Notifications.scheduleNotificationAsync({
      content: {
        title: '⏰ アラーム',
        body: label,
        sound: ALARM_SOUND,
        ...(Platform.OS === 'android' ? { channelId: ANDROID_CHANNEL_ID } : {}),
      },
      trigger: {
        type: Notifications.SchedulableTriggerInputTypes.DATE,
        date: new Date(fire.getTime() + i * BURST_INTERVAL_MS),
      },
    })
  );
  await Promise.all(jobs);
}

/** 鳴動中の停止：残りの予約を消し、通知センターからも消す */
export async function stopRinging(): Promise<void> {
  await cancelScheduled('stop');
  await Notifications.dismissAllNotificationsAsync();
}

export type PermissionStatus = {
  granted: boolean;
  /** OSの許可ダイアログをまだ出せるか。一度拒否されると二度と出せない */
  canAskAgain: boolean;
};

export async function getPermissionStatus(): Promise<PermissionStatus> {
  const { granted, canAskAgain } = await Notifications.getPermissionsAsync();
  return { granted, canAskAgain };
}

export async function requestPermission(): Promise<boolean> {
  const existing = await Notifications.getPermissionsAsync();
  if (existing.granted) return true;
  const result = await Notifications.requestPermissionsAsync();
  return result.granted;
}
