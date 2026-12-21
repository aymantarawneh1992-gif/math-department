# بوابة قسم الرياضيات — مدرسة شخبوط بن سلطان
Mathematics Department Portal. Static site (GitHub Pages).
Completion data and evidence photos are AES-GCM encrypted per teacher (`data/<term>/*.enc`);
passwords are never stored in this repository.

## Optional `results` block in `data/<term>/public.json`
Department-level reading of results shown in «البيانات والتحليل» (no student or teacher names):
```json
"results": {
  "label": ["التقييم المستمر الأول", "First continuous assessment"],
  "components": [["الاختبارات القصيرة", "Quizzes", "y"]],   // status: g strong · y fair · r needs work
  "summary": ["…", "…"],
  "actions": [["عنوان", "Title", "ما تقوله البيانات", "Finding", "الإجراء", "Action"]]
}
```
`templates/` holds the school-wide unified templates (same look in every department, adapted for mathematics) and the parent-report kit.

## «تحميل كل النماذج» (download all)
The library has one button that downloads every template as a ZIP (or only the current filter's templates).
The ZIPs live in `templates/zips/<category>.zip`. After adding, removing or changing a file in `templates/`
or a row in the `DL` list of `index.html`, rebuild them: `python3 tools/make_zips.py`.
