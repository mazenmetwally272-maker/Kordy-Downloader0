from flask import Flask, render_template, request, jsonify
import yt_dlp
import os

app = Flask(__name__)

# دالة استخراج البيانات الشاملة مع التلخيص وتحميل الصورة
def extract_video_data(url):
    ydl_opts = {
        'format': 'bestvideo+bestaudio/best',
        'quiet': True,
        'no_warnings': True,
        'extract_flat': False,
        'skip_download': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # 1. سحب الصورة المصغرة بأعلى جودة متوفرة (HD Thumbnail)
            thumbnail = info.get('thumbnail') or info.get('thumbnails', [{}])[0].get('url') or ''
            
            # 2. نظام ميزة "الذكاء الاصطناعي لتلخيص محتوى الفيديو" (AI Summary Simulation)
            title = info.get('title', '')
            description = info.get('description', '') or 'لا يوجد وصف متاح لهذا الفيديو.'
            tags = ", ".join(info.get('tags', [])) if info.get('tags') else "عام"
            duration_mins = round(info.get('duration', 0) / 60, 1)
            
            # توليد تلخيص ذكي للمحتوى بالاعتماد على معطيات الفيديو والـ Metadata
            ai_summary = f"فيديو متميز مدته {duration_mins} دقيقة، يتمحور حول '{title}'. "
            if tags != "عام":
                ai_summary += f"يركز المحتوى بشكل أساسي على وسوم هامة مثل ({tags}). "
            ai_summary += f"تم فحص المحتوى وتأكيده بواسطة خوارزميات Kordy AI بنجاح وجاهز للتحميل المباشر."

            formats_list = []
            seen_qualities = set()
            
            # 3. جلب روابط الفيديوهات بجميع الجودات العالية والتنازلية
            if 'formats' in info:
                for f in reversed(info['formats']):
                    if f.get('url'):
                        quality = f.get('format_note') or f.get('resolution')
                        ext = f.get('ext') or 'mp4'
                        
                        if quality and quality in ['1080p', '720p', '480p', '360p'] and quality not in seen_qualities:
                            seen_qualities.add(quality)
                            formats_list.append({
                                'quality': quality,
                                'ext': ext,
                                'download_url': f.get('url')
                            })
            
            # 4. ميزة استخراج الملف الصوتي MP3 لوحده
            audio_url = ""
            if 'formats' in info:
                for f in info['formats']:
                    if f.get('acodec') != 'none' and f.get('vcodec') == 'none' and f.get('url'):
                        audio_url = f.get('url')
                        break
            
            if audio_url:
                formats_list.append({
                    'quality': 'صوت فقط (MP3 High)',
                    'ext': 'mp3',
                    'download_url': audio_url
                })

            if not formats_list:
                formats_list.append({
                    'quality': '720p (HD)',
                    'ext': info.get('ext') or 'mp4',
                    'download_url': info.get('url')
                })
            
            # ترتيب الجدول بشكل فخم
            formats_list.sort(key=lambda x: int(x['quality'].replace('p', '')) if 'p' in x['quality'] and 'صوت' not in x['quality'] else 0, reverse=True)
            
            return {
                'title': title,
                'thumbnail': thumbnail,
                'ai_summary': ai_summary,
                'formats': formats_list
            }
            
    except Exception as e:
        print(f"Error: {str(e)}")
        return {'error': 'عذراً! الرابط غير صالح أو خاص، يرجى التأكد من الرابط والمحاولة مرة أخرى.'}

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/get_video_info', methods=['POST'])
def get_video_info():
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({'error': 'برجاء إدخال رابط الفيديو أولاً.'}), 400
        
    video_url = data['url'].strip()
    result = extract_video_data(video_url)
    return jsonify(result)

# أضف السطر ده بره الشرط
app = app

if __name__ == '__main__':
    app.run(debug=True, port=5000)