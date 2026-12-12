import { AudioPlayer, AudioStatus, createAudioPlayer, setAudioModeAsync } from 'expo-audio';

/**
 * アプリ自身が鳴らす音。
 *
 * 通知の音はマナーモードで消え、iOSの予約上限で約2分しか続かない。そこで
 * セット中は無音をループ再生してアプリを裏で生かしておき、時刻になったら
 * アプリ自身が「再生」用の音としてアラームを鳴らす（再生用の音はマナーモードを無視できる）。
 * アプリを終了されたときは鳴らせないので、通知のバーストは保険として残す。
 */

let configured = false;
let keepAlive: AudioPlayer | null = null;
let keepAliveSub: { remove: () => void } | null = null;
let alarm: AudioPlayer | null = null;

async function ensureAudioMode(): Promise<void> {
  if (configured) return;
  await setAudioModeAsync({
    playsInSilentMode: true,
    shouldPlayInBackground: true,
    // 寝る前に聴いている音楽などを止めないよう、他のアプリの音と混ぜる
    interruptionMode: 'mixWithOthers',
  });
  configured = true;
}

/**
 * 無音のループ再生を始める。
 * 再生中はネイティブ側から定期的に状態が届くので、それを時計代わりに onTick を呼ぶ
 * （裏にいる間もJSのタイマーに頼らず鳴動の判定ができるように）。
 */
export async function startKeepAlive(onTick: () => void): Promise<void> {
  await ensureAudioMode();
  if (!keepAlive) {
    keepAlive = createAudioPlayer(require('../assets/sounds/silence.wav'), { updateInterval: 1000 });
    keepAlive.loop = true;
  }
  keepAliveSub?.remove();
  keepAliveSub = keepAlive.addListener('playbackStatusUpdate', (_status: AudioStatus) => onTick());
  if (!keepAlive.playing) keepAlive.play();
}

export function isKeepAliveRunning(): boolean {
  return keepAlive?.playing ?? false;
}

export function stopKeepAlive(): void {
  keepAliveSub?.remove();
  keepAliveSub = null;
  keepAlive?.pause();
}

export async function startAlarmSound(): Promise<void> {
  await ensureAudioMode();
  if (!alarm) {
    alarm = createAudioPlayer(
      require('../assets/sounds/mixkit-uplifting-flute-notification-2317.wav')
    );
    alarm.loop = true;
  }
  alarm.volume = 1;
  alarm.seekTo(0);
  alarm.play();
}

export function stopAlarmSound(): void {
  alarm?.pause();
}

/** 長押しの途中で指が離れたとき、止めていたアラーム音をまた鳴らす */
export function resumeAlarmSound(): void {
  if (alarm && !alarm.playing) alarm.play();
}
