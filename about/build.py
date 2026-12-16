"""Build the About Us page.

Outputs (in site/):
  about-body.html   fragment loaded by the Wix custom element (page=about)
  about.html        standalone copy for GitHub Pages (canonical -> sielorobotics.com/about)

The copy lives in this file (BODY). Media lives in site/media/about/.
Run:  python3 about/build.py
"""
import json, re, sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
SITE = ROOT / 'site'
sys.path.insert(0, str(ROOT / 'news'))
from build import nav, FOOTER, standalone, LIVE, esc  # shared nav, footer and page wrapper

ABOUT_PATH = '/about'
TITLE = 'About Us'
DESC = ('Sielo Robotics began in 2023 when two power wheelchair users asked University of Ottawa engineering students '
        'to build them a robot. Read the story behind Arlo, our affordable robotic arm for wheelchair users.')

TOGGLE = ('<button type="button" class="vid-toggle" aria-label="Pause video" aria-pressed="false">'
          '<svg class="i-pause" viewBox="0 0 24 24" aria-hidden="true"><rect x="6.5" y="5" width="4" height="14" rx="1.2"/><rect x="13.5" y="5" width="4" height="14" rx="1.2"/></svg>'
          '<svg class="i-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.2v13.6a.8.8 0 0 0 1.2.7l11-6.8a.8.8 0 0 0 0-1.4l-11-6.8A.8.8 0 0 0 8 5.2z"/></svg>'
          '</button>')

def clip(name, label, w, h):
    return (f'<div class="clip">'
            f'<video data-inview muted loop playsinline preload="metadata" width="{w}" height="{h}" '
            f'poster="media/about/{name}.webp" src="media/about/{name}.mp4" aria-label="{esc(label)}"></video>'
            f'{TOGGLE}</div>')

def photo(name, alt, w, h, eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="media/about/{name}.webp" alt="{esc(alt)}" width="{w}" height="{h}" {load}>'

BODY = f'''<div class="sielo sielo-page" id="sielo-root" data-site-page="about">
{nav('about')}
<main class="sielo-about">

  <header class="hero">
    <div class="inner">
      <p class="eyebrow">Our story <span aria-hidden="true">/</span> 2023–today</p>
      <h1>It started with two people.</h1>
      <p class="lead">In 2023, two power wheelchair users, Charlotte and Sienna, began thinking about how technology could change their everyday lives. Living with cerebral palsy and arthrogryposis multiplex congenita (AMC), respectively, they required around-the-clock caregiver assistance. While they enjoyed full lives, they wanted a little more independence in everyday tasks they believed technology could make easier.</p>
      <p class="lead strong">So, they approached a group of engineering students at the University of Ottawa with a request: build them a robot.</p>
    </div>
    <figure class="hero-media">
      {clip('meeting-charlotte-sienna', 'Laila Burns laughing and talking with Charlotte and Sienna, who are seated in their power wheelchairs beside a gym court', 1280, 720)}
      <figcaption>A candid pre-interview outtake of Laila Burns, one of Sielo's co-founders, talking with Charlotte and Sienna.</figcaption>
    </figure>
  </header>

  <section class="split">
    <figure class="media">
      {photo('early-team', 'Six members of the early Sielo team, two of them power wheelchair users, gathered around a robotic arm prototype in a makerspace', 1400, 932)}
      <figcaption>The early Sielo team with an assistive robotic arm prototype in the University of Ottawa Makerspace.</figcaption>
    </figure>
    <div class="text">
      <p class="eyebrow">The beginning</p>
      <h2>From a student project to a bigger purpose.</h2>
      <p>Working with a limited student budget, the team developed its first robotic arm. They soon discovered that assistive robotic arms already existed, but some cost tens of thousands of dollars, putting them out of reach for many people.</p>
      <p>Our first instinct was to establish a not-for-profit, collect donations and build a robot for every person we met who needed one. But as we met more people, we began to wonder whether this approach could reach everyone we hoped to serve.</p>
    </div>
  </section>

  <section class="split flip">
    <div class="text">
      <p class="eyebrow">Our approach</p>
      <h2>Rethinking affordability.</h2>
      <p>We wanted to build something that could outlive its founders and continue making assistive robotics accessible for generations. We believed a financially sustainable company could reach more people than we could through donations alone. So we established a corporation, raised capital and invested in engineering.</p>
      <p>Our original goal of giving people access to robots at no cost to them never changed. By developing a fundamentally more affordable robot, we hoped to make it easier for insurers, public funding programs and charitable organizations to cover the cost over time.</p>
      <p>Instead of adapting a conventional robotic arm to a wheelchair, we started with wheelchair users and worked backwards: what tasks did they want to perform, what reach and payload did they need, and how did they want to control it?</p>
      <p>This allowed us to rethink the mechanical architecture and remove unnecessary complexity without relying on cheaper components or compromising quality.</p>
    </div>
    <figure class="media">
      {photo('talking-to-users', 'A Sielo team member sketching at a chalkboard while a power wheelchair user looks on in the workshop', 1400, 1050)}
      <figcaption>Discussing design ideas and everyday needs with a wheelchair user in our workshop.</figcaption>
    </figure>
  </section>

  <section class="statement" aria-label="Our principle">
    <p>Engineered for affordability, <span>not built cheaply.</span></p>
  </section>

  <section class="community">
    <div class="head">
      <p class="eyebrow">Designed with the community</p>
      <h2>Two voices became hundreds.</h2>
    </div>
    <div class="cols">
      <p>Throughout development, we have spoken with hundreds of wheelchair users, along with caregivers, occupational therapists and families. They shared what they wanted to accomplish, challenged our assumptions and tested our prototypes.</p>
      <p>Their feedback shaped the robot's mechanical structure, mounting system, range of motion and accessible controls. Our goal was to engineer around the tasks people actually wanted to do, without adding complexity that did not serve them.</p>
    </div>
    <div class="pair">
      <figure class="wide">
        {photo('testing-together', 'Rafaël pointing at an early robotic arm prototype while Cesar, seated in a power wheelchair, controls it with a joystick', 1600, 900)}
        <figcaption>Rafaël and Cesar testing an early robotic arm prototype together.</figcaption>
      </figure>
      <figure class="tall">
        {photo('raf-tammy-testing', 'Rafaël and Tammy laughing as Tammy, seated in a power wheelchair, tries a tablet control for an early prototype', 1100, 1273)}
        <figcaption>Rafaël and Tammy trying out an early prototype and its controls.</figcaption>
      </figure>
    </div>
    <dl class="stats">
      <div><dt>People consulted</dt><dd>300+</dd></div>
      <div><dt>Users tested</dt><dd>30+</dd></div>
      <div><dt>Robot iterations</dt><dd>5</dd></div>
    </dl>
  </section>

  <section class="today">
    <div class="inner">
      <figure class="media">
        {clip('sielo-team', 'Members of the Sielo team standing behind a power wheelchair user who is trying the robotic arm at a lab bench', 720, 1280)}
        <figcaption>The Sielo team working together with a wheelchair user in the lab.</figcaption>
      </figure>
      <div class="text">
        <p class="eyebrow">Where we are today</p>
        <h2>Becoming Sielo Robotics.</h2>
        <p>Through entrepreneurship competitions, research grants, investment and the support of our community, what began as a small group of students grew into a dedicated robotics company. We brought together engineers, researchers, accessibility specialists and people with lived experience, united by a belief that assistive technology should be accessible to the people who need it.</p>
        <p class="name">We named our company <strong>Sielo</strong>, a name inspired by Sienna and Charlotte, the two people whose ideas started it all.</p>
      </div>
    </div>
  </section>

  <section class="split arlo">
    <figure class="media">
      <img src="media/news/cover-guide-arlo.webp" alt="Arlo robotic arm mounted on a Permobil power wheelchair" width="1600" height="900" loading="lazy">
      <figcaption>Arlo, Sielo Robotics' robotic arm for wheelchair users (current design render).</figcaption>
    </figure>
    <div class="text">
      <p class="eyebrow">Our product</p>
      <h2>Meet Arlo.</h2>
      <p>Today, we are developing Arlo, a robotic arm for wheelchair users designed to help people with upper-limb mobility limitations perform everyday tasks with greater independence.</p>
    </div>
  </section>

  <section class="closing">
    <div class="inner">
      <h2>Independence shouldn't be a luxury.</h2>
      <p>We envision a future where assistive robotics is a practical, accessible part of everyday life. It all began with two people who asked whether technology could give them a little more independence. Everything we do today is a continuation of that conversation.</p>
      <div class="actions">
        <a href="index.html" class="btn btn-peach">Meet Arlo</a>
        <a href="index.html#people" class="btn btn-ghost">Meet the people shaping Arlo</a>
      </div>
    </div>
  </section>

</main>
{FOOTER}
__LD__
</div>
'''

LD = {
    '@context': 'https://schema.org', '@type': 'AboutPage',
    'name': 'About Sielo Robotics', 'url': LIVE + ABOUT_PATH, 'description': DESC,
    'mainEntity': {
        '@type': 'Organization', 'name': 'Sielo Robotics', 'url': LIVE,
        'logo': 'https://yugmil11.github.io/sielo-assests/site/media/logo.png',
        'description': 'Ottawa robotics company developing Arlo, an affordable robotic arm for wheelchair users.',
        'address': {'@type': 'PostalAddress', 'addressLocality': 'Ottawa', 'addressRegion': 'ON', 'addressCountry': 'CA'}
    }
}

if __name__ == '__main__':
    version = re.search(r"VERSION = '([^']+)'", (SITE / 'wix-element.js').read_text()).group(1)
    ld = '<script type="application/ld+json">' + json.dumps(LD, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    body = BODY.replace('__LD__', ld)
    (SITE / 'about-body.html').write_text(body, encoding='utf-8')
    (SITE / 'about.html').write_text(standalone(TITLE, DESC, ABOUT_PATH, body, version, 'mountPage'), encoding='utf-8')
    print('about ok', len(body), 'bytes')
