import mido
from mido import MidiFile, MidiTrack, MetaMessage

def merge_for_ableton(input_files, output_filename, target_bpm=120):
    # 에이블톤 표준에 가까운 480 PPQ 설정
    target_ppq = 120
    merged_midi = MidiFile(ticks_per_beat=target_ppq)
    new_track = MidiTrack()
    merged_midi.tracks.append(new_track)

    # 120 BPM 설정
    tempo = mido.bpm2tempo(target_bpm)
    new_track.append(MetaMessage('set_tempo', tempo=tempo, time=0))
    
    all_messages = []
    
    for file_path in input_files:
        mid = MidiFile(file_path)
        
        # [핵심] 현재 파일과 타겟 PPQ 사이의 비율 계산
        # 길이가 4배 줄어든다면 이 scale_factor가 시간을 올바르게 교정해줍니다.
        scale_factor = target_ppq / mid.ticks_per_beat
        
        for track in mid.tracks:
            abs_time = 0
            for msg in track:
                abs_time += msg.time
                
                # 메타 메시지 제외 (템포 중복 방지)
                if not msg.is_meta:
                    # 시간 스케일링 적용
                    scaled_time = int(abs_time * scale_factor)
                    all_messages.append((scaled_time, msg))

    # 절대 시간순 정렬
    all_messages.sort(key=lambda x: x[0])

    # 상대적 델타 타임으로 변환
    last_time = 0
    for abs_time, msg in all_messages:
        delta_time = abs_time - last_time
        new_track.append(msg.copy(time=delta_time))
        last_time = abs_time

    merged_midi.save(output_filename)
    print(f"✅ 에이블톤 최적화 완료: {output_filename} (PPQ: {target_ppq})")

# 실행
merge_for_ableton(['1.mid', '2.mid','3.mid'], 'ableton_fixed.mid', target_bpm=120)