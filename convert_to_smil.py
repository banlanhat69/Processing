import json
import os
from xml.etree.ElementTree import Element, SubElement, tostring, ElementTree
from xml.dom import minidom
import glob

json_files = sorted(glob.glob('*/*.json'))

audio_files = sorted(glob.glob('*/*.wav'))

smil_files = ['smil/' + out.split('\\')[-1].replace('json', 'smil') for out in json_files]

xml_files = ['xml/' + out.split('\\')[-1].replace('json', 'xml') for out in json_files]

opf_files = ['opf/' + out.split('\\')[-1].replace('json', 'opf') for out in json_files]

chapter_numbers = list(range(1,16))

metadata = {
    'title': 'Nỗi Oan Thì, Là, Mà',
    'creator': 'Nguyễn Đức Dân',
    'date': '2019',
    'description': 'Bài lủng củng, câu văn lắm thì, là, mà quá. Phê thế đúng, nhưng thật ra cũng chỉ đúng một phần, bởi rất nhiều trường hợp không thể thay thì, là, mà bằng một từ nào khác được mà không làm câu văn mất đi vẻ sinh động, hoặc làm giảm hẳn nghĩa đi. Vậy cần minh oan cho chúng (trích lời giới thiệu của tác giả). Liệu tác giả có minh oan được. Câu trả lời là còn hơn thế, tác giả kiến giải thêm nhiều điều về Tiếng Việt. Có thể tìm đọc thêm: Đi tìm bản sắc Tiếng Việt (Trịnh Sâm), Một sợi rơm vàng (Đào Thản).',
    'subject': 'Văn hoá - khảo cứu - ngôn ngữ',
    'publisher': 'NXB Trẻ',
    'source': '978-604-1-20913-8',
    'thumb': 'https://cdn1.fahasa.com/media/catalog/product/i/m/image_180593.jpg'
}

for file_idx in range(len(json_files)):
    chapter_num = chapter_numbers[file_idx]
    print(f'\n========== Converting file {file_idx + 1}/{len(json_files)} - Chapter {chapter_num} ==========')
    print(f'JSON: {json_files[file_idx]}')
    print(f'SMIL: {smil_files[file_idx]}')
    print(f'XML: {xml_files[file_idx]}')
    print(f'OPF: {opf_files[file_idx]}')
    
    with open(json_files[file_idx], 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f'Total sentences: {len(data)}')
    
    audio_filename = os.path.basename(audio_files[file_idx])
    xml_filename = os.path.basename(xml_files[file_idx])
    smil_filename = os.path.basename(smil_files[file_idx])
    
    dtbook = Element('dtbook')
    dtbook.set('xmlns', 'http://www.daisy.org/z3986/2005/dtbook/')
    dtbook.set('version', '2005-3')
    dtbook.set('xml:lang', 'vi')
    
    head_xml = SubElement(dtbook, 'head')
    
    meta_title = SubElement(head_xml, 'meta')
    meta_title.set('name', 'dc:Title')
    meta_title.set('content', f'{metadata["title"]} - Chương {chapter_num}')
    
    meta_creator = SubElement(head_xml, 'meta')
    meta_creator.set('name', 'dc:Creator')
    meta_creator.set('content', metadata['creator'])
    
    meta_date = SubElement(head_xml, 'meta')
    meta_date.set('name', 'dc:Date')
    meta_date.set('content', metadata['date'])
    
    meta_desc = SubElement(head_xml, 'meta')
    meta_desc.set('name', 'dc:Description')
    meta_desc.set('content', metadata['description'])
    
    meta_lang = SubElement(head_xml, 'meta')
    meta_lang.set('name', 'dc:Language')
    meta_lang.set('content', 'vi')
    
    meta_subject = SubElement(head_xml, 'meta')
    meta_subject.set('name', 'dc:Subject')
    meta_subject.set('content', metadata['subject'])
    
    meta_publisher = SubElement(head_xml, 'meta')
    meta_publisher.set('name', 'dc:Publisher')
    meta_publisher.set('content', metadata['publisher'])
    
    meta_source = SubElement(head_xml, 'meta')
    meta_source.set('name', 'dc:Source')
    meta_source.set('content', metadata['source'])
    
    meta_thumb = SubElement(head_xml, 'meta')
    meta_thumb.set('name', 'thumb')
    meta_thumb.set('content', metadata['thumb'])
    
    book = SubElement(dtbook, 'book')
    bodymatter = SubElement(book, 'bodymatter')
    level1 = SubElement(bodymatter, 'level1')
    
    h1 = SubElement(level1, 'h1')
    h1.set('id', 'chapter_title')
    h1.text = f'Chương {chapter_num}'
    
    for idx, item in enumerate(data):
        p = SubElement(level1, 'p')
        p.set('id', f'sent_{idx + 1}')
        p.text = item['sentence']
    
    rough_string_xml = tostring(dtbook, encoding='unicode')
    pretty_xml = minidom.parseString(rough_string_xml).toprettyxml(indent='  ')
    
    with open(xml_files[file_idx], 'w', encoding='utf-8') as f:
        f.write(pretty_xml)
    
    print(f'Saved XML to {xml_files[file_idx]}')
    
    smil = Element('smil')
    smil.set('xmlns', 'http://www.w3.org/2001/SMIL20/')
    
    head = SubElement(smil, 'head')
    meta = SubElement(head, 'meta')
    meta.set('name', 'dtb:totalElapsedTime')
    meta.set('content', f'{data[-1]["end_time"]:.3f}s')
    
    body = SubElement(smil, 'body')
    
    for idx, item in enumerate(data):
        par = SubElement(body, 'par')
        par.set('id', f'par_{idx + 1}')
        
        text_elem = SubElement(par, 'text')
        text_elem.set('src', f'{xml_filename}#sent_{idx + 1}')
        
        audio = SubElement(par, 'audio')
        audio.set('src', audio_filename)
        audio.set('clipBegin', f'{item["start_time"]:.6f}s')
        audio.set('clipEnd', f'{item["end_time"]:.6f}s')
    
    rough_string = tostring(smil, encoding='unicode')
    pretty = minidom.parseString(rough_string).toprettyxml(indent='  ')
    
    with open(smil_files[file_idx], 'w', encoding='utf-8') as f:
        f.write(pretty)
    
    print(f'Saved SMIL to {smil_files[file_idx]}')
    
    package = Element('package')
    package.set('xmlns', 'http://openebook.org/namespaces/oeb-package/1.0/')
    package.set('unique-identifier', 'uid')
    package.set('version', '1.0')
    
    metadata_elem = SubElement(package, 'metadata')
    
    dc_metadata = SubElement(metadata_elem, 'dc-metadata')
    dc_metadata.set('xmlns:dc', 'http://purl.org/dc/elements/1.1/')
    dc_metadata.set('xmlns:oebpackage', 'http://openebook.org/namespaces/oeb-package/1.0/')
    
    dc_title = SubElement(dc_metadata, 'dc:Title')
    dc_title.text = f'{metadata["title"]} - Chương {chapter_num}'
    
    dc_creator = SubElement(dc_metadata, 'dc:Creator')
    dc_creator.text = metadata['creator']
    
    dc_date = SubElement(dc_metadata, 'dc:Date')
    dc_date.text = metadata['date']
    
    dc_description = SubElement(dc_metadata, 'dc:Description')
    dc_description.text = metadata['description']
    
    dc_language = SubElement(dc_metadata, 'dc:Language')
    dc_language.text = 'vi'
    
    dc_subject = SubElement(dc_metadata, 'dc:Subject')
    dc_subject.text = metadata['subject']
    
    dc_publisher = SubElement(dc_metadata, 'dc:Publisher')
    dc_publisher.text = metadata['publisher']
    
    dc_source = SubElement(dc_metadata, 'dc:Source')
    dc_source.text = metadata['source']
    
    dc_identifier = SubElement(dc_metadata, 'dc:Identifier')
    dc_identifier.set('id', 'uid')
    dc_identifier.text = metadata['source']
    
    x_metadata = SubElement(metadata_elem, 'x-metadata')
    
    x_thumb = SubElement(x_metadata, 'meta')
    x_thumb.set('name', 'thumb')
    x_thumb.set('content', metadata['thumb'])
    
    manifest = SubElement(package, 'manifest')
    
    item_xml = SubElement(manifest, 'item')
    item_xml.set('id', 'text')
    item_xml.set('href', xml_filename)
    item_xml.set('media-type', 'application/x-dtbook+xml')
    
    item_smil = SubElement(manifest, 'item')
    item_smil.set('id', 'smil')
    item_smil.set('href', smil_filename)
    item_smil.set('media-type', 'application/smil')
    
    item_audio = SubElement(manifest, 'item')
    item_audio.set('id', 'audio')
    item_audio.set('href', audio_filename)
    item_audio.set('media-type', 'audio/mpeg')
    
    spine = SubElement(package, 'spine')
    
    itemref = SubElement(spine, 'itemref')
    itemref.set('idref', 'smil')
    
    rough_string_opf = tostring(package, encoding='unicode')
    pretty_opf = minidom.parseString(rough_string_opf).toprettyxml(indent='  ')
    
    with open(opf_files[file_idx], 'w', encoding='utf-8') as f:
        f.write(pretty_opf)
    
    print(f'Saved OPF to {opf_files[file_idx]}')

print('\n========== All files converted ==========')
