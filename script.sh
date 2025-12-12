data_path=$(pwd)

docker run -it --rm \
  -v ${data_path}:/data \
  mmcauliffe/montreal-forced-aligner:latest \
  mfa align /data/audio_text_11 /data/mfa_model/vietnamese_mfa.dict /data/mfa_model/vietnamese_mfa.zip /data/output \
  --beam 1000 --retry_beam 4000