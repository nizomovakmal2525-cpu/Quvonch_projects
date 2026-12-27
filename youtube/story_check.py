"""Exercise only the Gemini draft and editorial gate. No queue or voice access."""
import production

for arc,seconds,topic in [
        ('tale',30,'What if your shadow arrived one minute early and tried to warn you?'),
        ('mystery',55,'Why do wet stones look darker than dry stones?')]:
    settings=dict(language='en',seconds=seconds,style='classic',story=arc)
    draft=production.draft(dict(settings=settings,mode='topic',topic=topic),[])
    production.check_plan(draft,settings,[])
    print(f"::notice::Story {arc} · {len(draft['scenes'])} scenes · {len(draft['script'].split())} words · editorial checks passed")
