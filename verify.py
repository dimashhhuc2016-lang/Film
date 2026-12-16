"""Verify encoded delivery, using ffprobe and decoded video/audio."""
import json,subprocess as sp,numpy as np
name='Last-Oath-720p.mp4'
streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',name]))['streams']
video,audio=streams
assert (video['codec_name'],video['width'],video['height'],video['r_frame_rate'],video['nb_frames'])==('h264',1280,720,'24/1','360')
assert audio['codec_name']=='aac' and audio['channels']==2 and audio['sample_rate']=='48000'
assert all(float(s['duration'])==15 for s in streams)
def decode(args):
 return sp.check_output(['ffmpeg','-v','error','-i',name,*args,'-'])
v=np.frombuffer(decode(['-vf','scale=320:180','-pix_fmt','gray','-f','rawvideo']),np.uint8).reshape(360,180,320)
assert np.max(v[334:339])<10 and np.max(v[349])>100 and np.max(v[-1])<10
assert all(np.any(a!=b) for a,b in zip(v[:333],v[1:334]))
a=np.frombuffer(decode(['-f','f32le']),np.float32).reshape(-1,2)
assert np.max(np.abs(a[669600:678000]))<.001
assert np.max(np.abs(a[680000:684000]))>.25
print('H.264 / 1280x720 / 24 fps / 360 frames / AAC stereo 48000 Hz / 15.000 seconds')
print('334 moving frames, cut, title, fade, silence and title hit verified')
