import re
import json
import tgt
import glob
import sys

text_grid_files = sorted(glob.glob('output/*.TextGrid'))

sentence_files = glob.glob('*/*.txt')

audio_files = sorted(glob.glob('*/*.wav'))

output_files = [output_file.replace('wav', 'json') for output_file in audio_files]

for file_idx in range(len(text_grid_files)):
    print(f'\n========== Processing file {file_idx + 1}/{len(text_grid_files)} ==========')
    print(f'TextGrid: {text_grid_files[file_idx]}')
    print(f'Sentences: {sentence_files[file_idx]}')
    print(f'Audio: {audio_files[file_idx]}')
    print(f'Output: {output_files[file_idx]}')
    
    with open(sentence_files[file_idx], 'r', encoding='utf-8') as f:
        segmented_sentences = f.read().strip().split('\n')
    
    print(f'Total sentences: {len(segmented_sentences)}')
    
    timestamp_text = []
    alignments = tgt.io.read_textgrid(text_grid_files[file_idx])
    tier = alignments.get_tier_by_name('words')
    for word in tier._objects:
        for w in word.text.split(' '):
            if w.strip() == '':
                continue
            timestamp_text.append((word.start_time, word.end_time, w))
    
    print(f'Total words in TextGrid: {len(timestamp_text)}')
    
    idx = 0
    sentences_aligned = []
    
    for sent_idx, segmented_sentence in enumerate(segmented_sentences):
        if (len(segmented_sentence) == 0): continue
        segmented_sentence = segmented_sentence.strip()
        segmented_sentence = re.sub(r'\s{2,}', ' ', segmented_sentence)
        words = segmented_sentence.split(' ')
        only_words = [re.sub(r'[.,!?:;]', '', word).lower() for word in words 
                      if word in ['>' , '<'] or not re.match(r'^[^\w\s]+$', word)]
        for i, word in enumerate(only_words):
            if timestamp_text[idx + i][2] == '<unk>':
                continue
            if word != timestamp_text[idx + i][2]:
                print(f'WARNING: Mismatch in sentence {sent_idx + 1}')
                print(f'Segmented words: {only_words}')
                print(f'Timestamp words: {[t[2] for t in timestamp_text[idx:idx + len(only_words)]]}')
                print(f'{word} - {timestamp_text[idx + i][2]}')
                sys.exit(1)
                
        if idx >= len(timestamp_text):
            print(f'WARNING: Sentence {sent_idx + 1} exceeds timestamp data. Stopping.')
            break
        
        start_time = timestamp_text[idx][0]
        idx += len(only_words)
        
        if idx > len(timestamp_text):
            print(f'WARNING: Sentence {sent_idx + 1} exceeds timestamp data. Adjusting.')
            idx = len(timestamp_text)
        
        end_time = timestamp_text[idx - 1][1]
        
        sentences_aligned.append({
            'sentence': segmented_sentence,
            'start_time': start_time,
            'end_time': end_time
        })
        
        if (sent_idx + 1) % 50 == 0:
            print(f'Processed sentence {sent_idx + 1}/{len(segmented_sentences)}')
    
    print(f'Final aligned sentences: {len(sentences_aligned)}')
    print(f'Words consumed: {idx}/{len(timestamp_text)}')
    
    with open(output_files[file_idx], 'w', encoding='utf-8') as f:
        json.dump(sentences_aligned, f, ensure_ascii=False, indent=2)
    
    print(f'Saved to {output_files[file_idx]}')

print('\n========== All files processed ==========')
