import mido
import time
import rtmidi

def find_ms_gs_port(midiout):
    """
    利用可能なMIDI出力ポートから、"Microsoft GS Wavetable Synth" を含むポートのインデックスを返す。
    見つからなければ None を返す。
    """
    ports = midiout.get_ports()
    for i, port in enumerate(ports):
        if "Microsoft GS Wavetable Synth" in port:
            return i
    return None

def main():
    # 再生するMIDIファイルのパスを指定
    midi_file_path = "./sample/midi_sample.mid"  # ここを再生したいMIDIファイルのパスに変更してください
    midi_file = mido.MidiFile(midi_file_path)

    # python-rtmidi の MIDI 出力インスタンスを生成
    midiout = rtmidi.MidiOut()
    port_index = find_ms_gs_port(midiout)
    if port_index is not None:
        print("Microsoft GS Wavetable Synth ポートを使用します。")
        midiout.open_port(port_index)
    else:
        print("Microsoft GS Wavetable Synth ポートが見つかりませんでした。")
        ports = midiout.get_ports()
        if ports:
            print("代替として、最初のポートを使用します。")
            midiout.open_port(0)
        else:
            print("利用可能なポートが見つからないため、仮想ポートを作成します。")
            midiout.open_virtual_port("Virtual MIDI Output")

    print("MIDIファイルの再生を開始します...")
    # mido の play() は正しいタイミングでメッセージを生成し、内部でスリープ処理を行います。
    for msg in midi_file.play():
        if not msg.is_meta:
            midiout.send_message(msg.bytes())
    print("再生が終了しました。")

    midiout.close_port()

if __name__ == "__main__":
    main() 
