---
title: What fish is CY_7?
date: 2026-12-09
category: Identification
summary: How I measured a fossil fish without a head and compared it with X-rays of 74 living species to find its family.
keywords:
  - Alassa
  - Cyprus
  - Miocene
  - fossil
  - fish
  - fossil fish
  - identification
  - X-ray
  - measurements
  - morphometrics
  - Mahalanobis distance
  - PCA
  - ichthyology
  - palaeontology
  - Carangidae
  - jacks
  - Gempylidae
  - Pomatomidae
  - Centrolophidae
lang: en
slug: cy7-identification-en
---

# The specimen

## Description

CY_7 is a fish from [Alassa](../localities/alassa), where the sediments are dated to the Middle Miocene. The fossil is very well preserved, with details such as all the bones, the fins, the body, the fine structure of the fins, possibly scales and more. The rock is broken into two pieces: one with the tail, which is complete, and one with the body of the fish. Small pieces of its counterpart also survive. The head is missing, along with part of the body.

<figure>
  <img src="/images/cy_collection/sample7/U7_2.jpg" alt="CY_7: a fossil fish without a head on white rock, with a 2-euro coin next to it.">
  <figcaption>An amazing fossil fish. Its quality would not let me rest without a good identification.</figcaption>
</figure>

<figure hidden>
  <img src="/images/cy_collection/sample7/U7_1.jpg" alt="CY_7 before cleaning.">
  <figcaption>(?)Carangid - before cleaning</figcaption>
</figure>

<figure hidden>
  <img src="/images/cy_collection/sample7/U7_3.jpg" alt="Detail of the body of CY_7.">
  <figcaption>(?)Carangid - detail of the body</figcaption>
</figure>

<figure hidden>
  <img src="/images/cy_collection/sample7/U7_4.jpg" alt="Detail of the tail of CY_7.">
  <figcaption>(?)Carangid - detail of the tail</figcaption>
</figure>

The body stays deep until well back, then narrows suddenly into the tail stalk. The dorsal and the anal fin are long and reach the tail stalk. The tail fin has a large fork. In front of one of the fins at least 3 smooth spines can be seen (there may be more on the missing piece), separate from the fin.

On the tail there are also some things that look like plates or shields, but I am not sure. If they are scales, they would point to [Carangidae](../tree/animalia/chordata/osteichthyes/actinopterygii/carangidae/carangidae), which often have spiny plates along the lateral line of the tail ([FishBase](https://www.fishbase.se/Summary/FamilySummary.php?ID=314#:~:text=Scales%20along%20lateral%20line%20often%20modified%20into%20spiny%20scutes)).

## The first identification

I first posted it on myFOSSIL[^myfossil]. Someone there identified it as an [Actinopterygian](../tree/animalia/chordata/osteichthyes/actinopterygii/actinopterygii), and for quite a while I did not look into it any further.

In November 2026 I started auditing the identifications in the collection, with the help of artificial intelligence for gathering data and for emotional support (lol). When I got to CY_7, I decided to make the most of how well the fossil was preserved.

[^myfossil]: [myFOSSIL](https://web.archive.org/web/2025/https://myfossil.org/) was an online community for amateur and professional palaeontologists, run by the [Florida Museum of Natural History](https://www.floridamuseum.ufl.edu/fossilproject/blog/the-fossil-project-personal-reflections-recognition-and-thanks/#:~:text=The%20funding%20from%20NSF%20officially%20came%20to%20an%20end%20on%2030%20September%202019&text=supported%20until%20at%20least%202022). It started in 2014 with funding from the US [National Science Foundation (NSF)](https://archive.news.ufl.edu/articles/2014/02/uf-receives-197-million-nsf-grant-to-develop-paleontology-network.html#:~:text=National%20Science%20Foundation%20grant%20to%20create%20a%20nationwide%20network%20of%20amateur%20and%20professional%20paleontologists). The funding ended in September 2019, and the museum planned to keep the site running until 2022. Today it no longer exists. A pity.

## Which way up?

In a fossil fish without a head like this one, it is easy to mix up the back with the belly.

One way to tell is the tip of the backbone. In teleosts the tip turns up towards the back, and the hypural bones sit under it ([Cumplido et al. 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7268543#:~:text=The%20terminal%20compound%20centrum%20has%20a%20half%20hourglass%20shape,the%20base%20of%20the%20hypural%201), fig. 2). On CY_7 the two faces show opposite things, so we cannot tell where the back is.

In photo 4 the tip of the backbone *seems* to turn upwards, so the back would be on top:

<figure>
  <picture>
    <source srcset="media/cy7-identification/webp_dir/cy7-orientation.webp 1x" type="image/webp">
    <img src="media/cy7-identification/cy7-orientation.jpg" alt="The base of the tail of CY_7 with a red circle around the last vertebra, green lines on the rays of the upper lobe and orange lines on the rays of the lower one.">
  </picture>
  <figcaption>The base of the tail of CY_7 - in red the last vertebra, its tip seeming to turn upwards; in green the rays of the upper lobe, in orange the rays of the lower lobe.</figcaption>
</figure>

On the counterpart (taken from photo 2) the bone marked at the tip turns upwards. This matches the "lower" side of the rock, where the break is, so the back would be at the bottom.

<figure>
  <picture>
    <source srcset="media/cy7-identification/webp_dir/cy7-tail-tip.webp 1x" type="image/webp">
    <img src="media/cy7-identification/cy7-tail-tip.jpg" alt="The counterpart of the tail of CY_7, with yellow dots on the outline of the tip of the backbone and pink dots along its axis.">
  </picture>
  <figcaption>The counterpart of the tail of CY_7 - in yellow the outline of the tip, in pink the axis down the middle. The photo was enlarged and cleaned up on the computer.</figcaption>
</figure>

If the back is on top, the separate spines belong to the dorsal fin. If it is at the bottom, they belong to the anal fin. So I will compare CY_7 with the families twice, once with the back up and once with the back down. Switching from one to the other changes which fin of the fossil I compare with the dorsal and which with the anal fin of the known fish.

# Method

## Settling family matters

I started by setting what the fossil shows next to the fish already found at the same place:


**1. What the photos show.** A tail with a deep fork. One fin on each side that reaches the tail. One is not preserved whole, but as far as can be seen it looks symmetrical with the other. A quick count gives about 22 rays on the fin that is preserved whole, which are branched and possibly segmented. In front of the whole fin, separately, 3-4 spines/rays can be seen.

**2. Which fish are found at Alassa.** From what I found at first, the most common fish at Alassa are pipefish (Syngnathidae), and less often sardines (Alosidae) and cutlassfish (Trichiuridae) ([Martill & Barker 2006](https://clubgeologiqueidf.fr/wp-content/uploads/2021/02/Fossile-dargonaute-sud-de-Chypre.pdf#page=2), p. 1036).

These do not match what we see in the fossil very well:
- Syngnathidae have hard scales and an elongated shape<sup><a href="#cy7-src-syngnathidae" aria-label="Sources for Syngnathidae">13</a></sup>.
- Alosidae typically have one dorsal fin over the middle of the body, a short-based anal fin whose origin lies well behind the dorsal-fin base, a forked tail, and no true fin spines<sup><a href="#cy7-src-alosidae" aria-label="Sources for Alosidae">12</a></sup>.
- Trichiuridae have a very small tail or none at all<sup><a href="#cy7-src-trichiuridae" aria-label="Sources for Trichiuridae">16</a></sup>.

<div class="cy7-family-photos">
<figure style="--ar: 0.751">
  <img src="/images/cy_collection/sample28/U28_3.jpg" alt="CY_28: hard scales of a pipefish, brown, in a long narrow row on white rock, with a 2-euro coin.">
  <figcaption>Pipefish from Alassa - its hard scales (<a href="../tree/animalia/chordata/osteichthyes/actinopterygii/syngnathidae/syngnathidae#sample-CY_28">CY_28</a>)</figcaption>
</figure>
<figure style="--ar: 0.667">
  <img src="media/cy7-identification/cy7-live-syngnathidae.jpg" alt="A live pipefish on the sea floor, long and thin like a twig, over pebbles.">
  <figcaption>Live pipefish - elongated body. <small>Photo: <a href="https://commons.wikimedia.org/wiki/File:Aguja_mula_(Syngnathus_typhle),_Xwejni_Bay,_Gozo,_Malta,_2021-08-23,_DD_42.jpg">Diego Delso</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0">CC BY-SA 4.0</a></small></figcaption>
</figure>
<figure style="--ar: 1.938">
  <img src="media/cy7-identification/cy7-live-sardina-pilchardus.jpg" width="1682" height="868" alt="European sardines swimming together in the Ligurian Sea. Several are seen side-on, with a short dorsal fin midway along the back.">
  <figcaption>An alosid school in the Ligurian Sea. <small>Photo by <a href="https://commons.wikimedia.org/wiki/File:Sardina_pilchardus.jpg">Alessandro Duci</a> (public domain).</small></figcaption>
</figure>
<figure style="--ar: 0.75">
  <img src="media/cy7-identification/cy7-live-trichiuridae.jpg" alt="A live cutlassfish upright in the water, with a long dorsal fin and a body that narrows to the tip without a tail.">
  <figcaption>Live cutlassfish - the body narrows to the tip without a tail. <small>Photo: <a href="https://commons.wikimedia.org/wiki/File:Trichiurus_lepturus_Umitamago.jpg">Totti</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0">CC BY-SA 4.0</a></small></figcaption>
</figure>
</div>

<figure>
  <picture>
    <source srcset="media/cy7-identification/webp_dir/cy7-spines.webp 1x" type="image/webp">
    <img src="media/cy7-identification/cy7-spines.jpg" alt="CY_7 up close: red dots around the separate spines and blue dots at the start of the preserved fin.">
  </picture>
  <figcaption>The spines of CY_7 - in red the separate spines, in blue the start of the preserved fin.</figcaption>
</figure>

Since I am not an expert, I turned to Claude to do research and find the families the specimen might belong to. The table shows, for 19 families, what fits for each one, taking into account the two possible orientations of the fossil (back up or back down).

<table class="cy7-screen" id="cy7-family-table">
  <caption>
    <img class="cy7-screen-key" src="media/cy7-identification/cy7-table-key-en.svg" alt="Drawing showing the separate dorsal fin, the separate spines in front of the anal fin, the soft rays of each fin, the fork of the tail and finlets.">
    <strong>Which family has these traits together?</strong>
    CY_7 shows separate spines or rays in front of the anal or dorsal fin, a deep fork in the tail, and continuous rays all the way back in both the dorsal and the anal fin, without finlets.
  </caption>
  <thead>
    <tr>
      <th scope="col">Families<small>Marked <span class="cy7-xray">●</span>: the ten families compared with the fossil using quantitative methods</small></th>
      <th scope="col">Fits with the back up?<small>The spines would be on a separate <b>dorsal</b> fin, in front of the rear dorsal. Only the rear end of the anal fin is preserved.</small></th>
      <th scope="col">Fits with the back down?<small>The spines would be on a separate <b>anal</b> fin, in front of the rear anal. Only the rear end of the dorsal fin is preserved.</small></th>
    </tr>
  </thead>
  <tbody>
    <tr class="cy7-group"><th scope="rowgroup" colspan="3">Families that fit</th></tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Carangidae.svg" alt="" width="72"><span title="Carangidae">Carangidae</span><sup><a href="#cy7-src-carangidae" aria-label="Sources for Carangidae">1</a></sup><span class="cy7-xray" title="Compared using measurements"><span aria-hidden="true">●</span><span class="cy7-sr">Compared using measurements</span></span></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Fits">✓</b> They have a front dorsal fin with spines, a rear one with one spine and 18-37 soft rays, and a deep fork in the tail.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Probably not">?✗</b> At most two separate spines in front of the anal fin; fewer than those seen on the fossil.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Ruvettus.svg" alt="" width="72"><span title="Gempylidae">Gempylidae</span><sup><a href="#cy7-src-gempylidae" aria-label="Sources for Gempylidae">2</a></sup><span class="cy7-xray" title="Compared using measurements"><span aria-hidden="true">●</span><span class="cy7-sr">Compared using measurements</span></span></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Fits">✓</b> They have a front dorsal fin with spines, and a rear one with 0-1 spine and 17-44 soft rays. The tail is forked.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Probably not">?✗</b> At most two separate spines in front of the anal fin; fewer than those seen on the fossil.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Nomeus.svg" alt="" width="72"><span title="Nomeidae">Nomeidae</span><sup><a href="#cy7-src-nomeidae" aria-label="Sources for Nomeidae">3</a></sup><span class="cy7-xray" title="Compared using measurements"><span aria-hidden="true">●</span><span class="cy7-sr">Compared using measurements</span></span></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Fits">✓</b> They have two separate dorsal fins, the front one with spines and the rear one with 0-3 spines and 15-32 soft rays. The tail is forked.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Maybe">?✓</b> The pelvic fins are long. If one is folded back on the fossil, its rays could be the ones seen separately in front of the anal fin.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Pomatomus.svg" alt="" width="72"><span title="Pomatomidae">Pomatomidae</span><sup><a href="#cy7-src-pomatomidae" aria-label="Sources for Pomatomidae">4</a></sup><span class="cy7-xray" title="Compared using measurements"><span aria-hidden="true">●</span><span class="cy7-sr">Compared using measurements</span></span></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Fits">✓</b> A separate first dorsal fin with hard spines. The second has one spine and 13-28 soft rays. The tail is forked.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Ruled out">✗</b> They do not have a second, separate anal fin.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Sparidae.svg" alt="" width="72"><span title="Sparidae">Sparidae</span><sup><a href="#cy7-src-sparidae" aria-label="Sources for Sparidae">5</a></sup><span class="cy7-xray" title="Compared using measurements"><span aria-hidden="true">●</span><span class="cy7-sr">Compared using measurements</span></span></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Ruled out">✗</b> A single continuous dorsal fin.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Maybe">?✓</b> The pelvic fins are long. If one is folded back on the fossil, its rays could be the ones seen separately in front of the anal fin.</td>
    </tr>
  </tbody>
  <tbody>
    <tr class="cy7-group"><th scope="rowgroup" colspan="3">Families that do not fit</th></tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Tetragonurus.svg" alt="" width="72"><span title="Tetragonuridae">Tetragonuridae</span><sup><a href="#cy7-src-tetragonuridae" aria-label="Sources for Tetragonuridae">6</a></sup></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Probably not">?✗</b> The rear dorsal and the anal fin end well before the tail. They do have two dorsal fins, though.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Ruled out">✗</b> A single anal fin.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Lampris.svg" alt="" width="72"><span title="Lampridae">Lampridae</span><sup><a href="#cy7-src-lampridae" aria-label="Sources for Lampridae">14</a></sup></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Ruled out">✗</b> A single continuous dorsal fin.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Probably not">?✗</b> A single anal fin; though it reaches the pelvic fins, so those could be what is seen separately on the fossil. But at that point the body shape is very distinctive, and that is not seen on the fossil.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Mene.svg" alt="" width="72"><span title="Menidae">Menidae</span><sup><a href="#cy7-src-menidae" aria-label="Sources for Menidae">15</a></sup></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Ruled out">✗</b> A single continuous dorsal fin.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Probably not">?✗</b> A single anal fin; though it reaches the pelvic fins, so those could be what is seen separately on the fossil. But at that point the body shape is very distinctive, and that is not seen on the fossil.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Trichiurus.svg" alt="" width="72"><span title="Trichiuridae">Trichiuridae</span><sup><a href="#cy7-src-trichiuridae" aria-label="Sources for Trichiuridae">16</a></sup></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Ruled out">✗</b> Their tail is small or absent. A single dorsal fin, sometimes with a notch in the middle but not split in two.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Ruled out">✗</b> Their tail is small or absent. The anal fin is low, with at most two spines standing separately in front of it - not enough for CY_7.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Peprilus.svg" alt="" width="72"><span title="Stromateidae">Stromateidae</span><sup><a href="#cy7-src-stromateidae" aria-label="Sources for Stromateidae">7</a></sup><span class="cy7-xray" title="Compared using measurements"><span aria-hidden="true">●</span><span class="cy7-sr">Compared using measurements</span></span></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Ruled out">✗</b> A single continuous dorsal fin.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Ruled out">✗</b> A single continuous anal fin.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Icichthys.svg" alt="" width="72"><span title="Centrolophidae">Centrolophidae</span><sup><a href="#cy7-src-centrolophidae" aria-label="Sources for Centrolophidae">8</a></sup><span class="cy7-xray" title="Compared using measurements"><span aria-hidden="true">●</span><span class="cy7-sr">Compared using measurements</span></span></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Ruled out">✗</b> A single continuous dorsal fin.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Ruled out">✗</b> A single continuous anal fin.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Brama.svg" alt="" width="72"><span title="Bramidae">Bramidae</span><sup><a href="#cy7-src-bramidae" aria-label="Sources for Bramidae">9</a></sup><span class="cy7-xray" title="Compared using measurements"><span aria-hidden="true">●</span><span class="cy7-sr">Compared using measurements</span></span></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Ruled out">✗</b> A single continuous dorsal fin.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Ruled out">✗</b> A single continuous anal fin.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Polymixia.svg" alt="" width="72"><span title="Polymixiidae">Polymixiidae</span><sup><a href="#cy7-src-polymixiidae" aria-label="Sources for Polymixiidae">10</a></sup><span class="cy7-xray" title="Compared using measurements"><span aria-hidden="true">●</span><span class="cy7-sr">Compared using measurements</span></span></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Ruled out">✗</b> A single continuous dorsal fin.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Ruled out">✗</b> A single continuous anal fin.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Coryphaena.svg" alt="" width="72"><span title="Coryphaenidae">Coryphaenidae</span><sup><a href="#cy7-src-coryphaenidae" aria-label="Sources for Coryphaenidae">11</a></sup></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Ruled out">✗</b> A single continuous dorsal fin.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Ruled out">✗</b> A single continuous anal fin.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Alosidae.svg" alt="" width="72"><span title="Alosidae">Alosidae</span><sup><a href="#cy7-src-alosidae" aria-label="Sources for Alosidae family traits">12</a></sup></th>
      <td colspan="2"><span class="cy7-case">Both orientations</span><b aria-label="Probably not">?✗</b> In Alosidae the anal fin base is further behind the dorsal fin base. As far as can be seen from the fossil, they look like they overlap quite a lot. Also, Alosidae have no spines on their fins.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Syngnathus.svg" alt="" width="72"><span title="Syngnathidae">Syngnathidae</span><sup><a href="#cy7-src-syngnathidae" aria-label="Sources for Syngnathidae">13</a></sup></th>
      <td><span class="cy7-case">Back up · dorsal</span><b aria-label="Ruled out">✗</b> A single continuous dorsal fin.</td>
      <td><span class="cy7-case">Back down · anal</span><b aria-label="Ruled out">✗</b> A single continuous anal fin, or none at all.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Zenopsis.svg" alt="" width="72"><span title="Zeidae">Zeidae</span><sup><a href="#cy7-src-zeidae" aria-label="Sources for Zeidae">17</a></sup><span class="cy7-xray" title="Compared using measurements"><span aria-hidden="true">●</span><span class="cy7-sr">Compared using measurements</span></span></th>
      <td colspan="2"><span class="cy7-case">Both orientations</span><b aria-label="Ruled out">✗</b> Their tail is rounded, without a fork. The rays of the dorsal and anal fin are unbranched.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Capros.svg" alt="" width="72"><span title="Caproidae">Caproidae</span><sup><a href="#cy7-src-caproidae" aria-label="Sources for Caproidae">18</a></sup></th>
      <td colspan="2"><span class="cy7-case">Both orientations</span><b aria-label="Ruled out">✗</b> Their tail is rounded, without a fork.</td>
    </tr>
    <tr>
      <th scope="row"><img src="media/cy7-identification/silhouettes/Scomber.svg" alt="" width="72"><span title="Scombridae">Scombridae</span><sup><a href="#cy7-src-scombridae" aria-label="Sources for Scombridae">19</a></sup></th>
      <td colspan="2"><span class="cy7-case">Both orientations</span><b aria-label="Ruled out">✗</b> They have finlets between the tail and the dorsal and anal fins. On the fossil the fins reach the tail.</td>
    </tr>
  </tbody>
</table>

<details class="cy7-notes">
  <summary>Sources for the traits</summary>
  <p>For each family, the sources are its FishBase description and the matching FAO guide.</p>
  <ol>
    <li id="cy7-src-carangidae"><b>Carangidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=314#:~:text=Large%20juveniles%20and%20adults%20with%202%20dorsal%20fins,Widely%20forked%20caudal%20fin">FishBase</a> · <a href="https://www.fao.org/4/x2400e/x2400e51.pdf">FAO</a>.</li>
    <li id="cy7-src-gempylidae"><b>Gempylidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=414#:~:text=Body%20elongate%3B%20compressed,Caudal%20fin%20present">FishBase</a> · <a href="https://www.fao.org/4/t0539e/t0539e05.pdf">FAO</a>.</li>
    <li id="cy7-src-nomeidae"><b>Nomeidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=422#:~:text=First%20dorsal%20fin%20with%209%2D12%20slender%20spines,soft%20rays%2014%2D30">FishBase</a> · <a href="https://www.fao.org/4/y4162e/y4162e55.pdf#page=3">FAO</a>.</li>
    <li id="cy7-src-pomatomidae"><b>Pomatomidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=311#:~:text=Dorsal%20fins%202%3B%20D1%207%2D8%20spines,13%2D28%20soft%20rays">FishBase</a> · <a href="https://www.fao.org/4/y4162e/y4162e05.pdf">FAO</a>.</li>
    <li id="cy7-src-sparidae"><b>Sparidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=330#:~:text=Dorsal%20fin%20usually%20having%2010%2D13%20spines,soft%20rays%208%2D14">FishBase</a> · <a href="https://www.fao.org/4/e9163e/e9163e4h.pdf">FAO</a>.</li>
    <li id="cy7-src-tetragonuridae"><b>Tetragonuridae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=424#:~:text=Spinous%20dorsal%20fin%20with%2010%2D20%20short%20spines,soft%20rays%2010%2D16">FishBase</a> · <a href="https://www.fao.org/4/y4162e/y4162e56.pdf">FAO</a>.</li>
    <li id="cy7-src-stromateidae"><b>Stromateidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=425#:~:text=Continuous%20dorsal%20fin,soft%20rays%2030%2D50">FishBase</a> · <a href="https://www.fao.org/4/y4162e/y4162e56.pdf#page=2">FAO</a>.</li>
    <li id="cy7-src-centrolophidae"><b>Centrolophidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=421#:~:text=Continuous%20dorsal%20fin,usually%203%20of%20which%20are%20spines">FishBase</a> · <a href="https://www.fao.org/4/y4162e/y4162e55.pdf">FAO</a>.</li>
    <li id="cy7-src-bramidae"><b>Bramidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=319#:~:text=Dorsal%20fin%20extending%20over%20length%20of%20body%20in%20some,anal%20spines%20lost">FishBase</a> · <a href="https://www.fao.org/4/y0770e/y0770e05.pdf">FAO</a>.</li>
    <li id="cy7-src-polymixiidae"><b>Polymixiidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=238#:~:text=Continuous%20dorsal%20fin%3B%204%2D6%20spines,13%2D17%20soft%20rays">FishBase</a> · <a href="https://www.fao.org/4/y4161e/y4161e24.pdf#page=9">FAO</a>.</li>
    <li id="cy7-src-coryphaenidae"><b>Coryphaenidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=315#:~:text=The%20single%20dorsal%20fin%20originates%20on%20the%20head,Deeply%20forked%20caudal%20fin">FishBase</a> · <a href="https://www.fao.org/4/x2400e/x2400e50.pdf#page=8">FAO</a>.</li>
    <li id="cy7-src-alosidae"><b>Alosidae</b> · <a href="https://biogeodb.stri.si.edu/sftep/en/thefishes/taxon/5973/on#:~:text=dorsal%20fin%20single%2C%20over%20the%20middle%20of%20the%20body,its%20origin%20well%20behind%20dorsal%20fin%20base">Shorefishes of the Eastern Pacific family diagnosis</a>.</li>
    <li id="cy7-src-syngnathidae"><b>Syngnathidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=258#:~:text=A%20series%20of%20bony%20rings%20encloses%20elongate%20body,Some%20without%20caudal%20fin">FishBase</a> · <a href="https://www.fao.org/4/y4161e/y4161e42.pdf">FAO</a>.</li>
    <li id="cy7-src-lampridae"><b>Lampridae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=222#:~:text=Dorsal%20fin%20long%2C%20usually%20with%2050%2D55%20rays,Pelvic%20fin%20with%2015%2D17%20rays">FishBase</a> · <a href="https://www.fao.org/4/y4161e/y4161e24.pdf">FAO</a>.</li>
    <li id="cy7-src-menidae"><b>Menidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=317#:~:text=Disclike%20body,First%20pelvic%20fin%20ray%20in%20adult%20very%20elongated">FishBase</a> · <a href="https://www.fao.org/4/y0770e/y0770e02.pdf">FAO</a>.</li>
    <li id="cy7-src-trichiuridae"><b>Trichiuridae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=415#:~:text=Dorsal%20fin%20very%20long,Caudal%20fin%20small%2C%20if%20present">FishBase</a> · <a href="https://www.fao.org/4/y0870e/y0870e35.pdf#page=1">FAO</a>.</li>
    <li id="cy7-src-zeidae"><b>Zeidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=249#:~:text=Dorsal%20fins%202%3B%20D1%207%2D10%20spines,20%2D39%20soft%20rays">FishBase</a> · <a href="https://www.fao.org/4/y4161e/y4161e41.pdf#page=5">FAO</a>.</li>
    <li id="cy7-src-caproidae"><b>Caproidae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=252#:~:text=Rounded%20caudal%20fin">FishBase</a> · <a href="https://www.fao.org/4/t0438f/T0438F04.pdf#page=6">FAO</a>.</li>
    <li id="cy7-src-scombridae"><b>Scombridae</b> · <a href="https://www.fishbase.se/Summary/FamilySummary.php?ID=416#:~:text=The%202%20dorsal%20fins%20separate,finlets%20behind%20second%20dorsal%20and%20anal%20fins">FishBase</a> · <a href="https://www.fao.org/4/y4162e/y4162e52.pdf">FAO</a>.</li>
  </ol>
</details>

## Measurements

### The fossil

#### The marks


I marked the photos of the fossil three times over three days, to see how much my measurements differ from one time to the next and to estimate roughly how reliable each one is.

In the images the dot is the average of the three repeats and the cloud around it shows how much my marks differ.

<div class="cy7-metric cy7-marks">
<div>

**Backbone.** **T** is where the last vertebra seems to end and the hypural bones begin, the flat bones that open like a fan ([Cumplido et al. 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7268543#:~:text=The%20terminal%20compound%20centrum%20has%20a%20half%20hourglass%20shape,the%20base%20of%20the%20hypural%201), fig. 2). Moving from T towards the head, I put a mark on every joint I could make out.

</div>
<figure><img src="media/cy7-identification/cy7-marks-backbone.svg" width="640" height="394" alt="The joints of the backbone of CY_7 in photo 2 on two pieces, with white dots and clouds around them, and T at its end. An enlarged view shows T and the first two joints."><figcaption>The joints of the backbone and T.</figcaption></figure>
</div>

There is also a small piece, the "counterpart", which is the imprint of the tail on the opposite piece of the rock. I took these measurements using both pieces. On the computer I flipped the counterpart and laid it over the main piece so that they match exactly. I also added a slider to switch easily between the two "versions" of the fossil. This way I marked the vertebrae of the tail as well as I could.

<figure id="cy7-pair" class="cy7-pair">
  <div style="position:relative;max-width:1200px;aspect-ratio:3/2;overflow:hidden;border-radius:8px;background:#272218">
    <img src="media/cy7-identification/cy7-pair-main.jpg" width="1200" height="800" alt="The tail stalk of CY_7 on the main slab." style="position:absolute;inset:0;width:100%;height:100%;display:block">
    <img id="cy7-pair-cp" src="media/cy7-identification/cy7-pair-counterpart.jpg" width="1200" height="800" alt="The tail stalk of CY_7: left of the vertical line is the main piece of the rock, right of it the counterpart, flipped and shifted to match. The large circles show the tip of the last vertebra, T, and the small ones the joints between vertebrae. All three repeats are shown, each in a different colour." style="position:absolute;inset:0;width:100%;height:100%;display:block;clip-path:inset(0 0 0 50%)">
    <svg viewBox="0 0 1200 800" aria-hidden="true" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none"><circle cx="911.6" cy="238.6" r="14" fill="none" stroke="#e9b44c" stroke-width="3"/><circle cx="850.8" cy="262.4" r="9" fill="none" stroke="#e9b44c" stroke-width="3"/><circle cx="667.6" cy="344.8" r="9" fill="none" stroke="#e9b44c" stroke-width="3"/><circle cx="565.0" cy="394.4" r="9" fill="none" stroke="#e9b44c" stroke-width="3"/><circle cx="451.4" cy="447.4" r="9" fill="none" stroke="#e9b44c" stroke-width="3"/><circle cx="341.2" cy="533.6" r="9" fill="none" stroke="#e9b44c" stroke-width="3"/><circle cx="220.2" cy="624.2" r="9" fill="none" stroke="#e9b44c" stroke-width="3"/><circle cx="910.4" cy="238.2" r="14" fill="none" stroke="#5fd3c6" stroke-width="3"/><circle cx="818.4" cy="267.8" r="9" fill="none" stroke="#5fd3c6" stroke-width="3"/><circle cx="685.6" cy="336.6" r="9" fill="none" stroke="#5fd3c6" stroke-width="3"/><circle cx="568.6" cy="393.6" r="9" fill="none" stroke="#5fd3c6" stroke-width="3"/><circle cx="433.4" cy="465.2" r="9" fill="none" stroke="#5fd3c6" stroke-width="3"/><circle cx="332" cy="535.4" r="9" fill="none" stroke="#5fd3c6" stroke-width="3"/><circle cx="218" cy="617.2" r="9" fill="none" stroke="#5fd3c6" stroke-width="3"/><circle cx="915.2" cy="244" r="14" fill="none" stroke="#f2f2f2" stroke-width="3"/><circle cx="830.6" cy="271.8" r="9" fill="none" stroke="#f2f2f2" stroke-width="3"/><circle cx="702.4" cy="338.2" r="9" fill="none" stroke="#f2f2f2" stroke-width="3"/><circle cx="565.8" cy="389.6" r="9" fill="none" stroke="#f2f2f2" stroke-width="3"/><circle cx="435.0" cy="454.2" r="9" fill="none" stroke="#f2f2f2" stroke-width="3"/><circle cx="331.4" cy="538.6" r="9" fill="none" stroke="#f2f2f2" stroke-width="3"/><circle cx="208.2" cy="626.2" r="9" fill="none" stroke="#f2f2f2" stroke-width="3"/></svg>
    <div id="cy7-pair-line" aria-hidden="true" style="position:absolute;top:0;bottom:0;left:50%;width:2px;margin-left:-1px;background:#faf4e5;box-shadow:0 0 4px rgba(0,0,0,.6)"></div>
  </div>
  <label style="display:flex;align-items:center;gap:8px;margin-top:8px">Counterpart <input id="cy7-pair-slider" type="range" min="0" max="100" value="50" style="flex:1;min-width:0" aria-label="Drag the slider to see the main fossil and its counterpart."> Main piece</label>
  <figcaption>The tail stalk of CY_7: left of the vertical line is the main piece of the rock, right of it the counterpart, flipped and shifted to match. The large circles show the tip of the last vertebra, T, and the small ones the joints between vertebrae. All three repeats are shown, each in a different colour.</figcaption>
</figure>

<script>
(function () {
  var cp = document.getElementById("cy7-pair-cp"), line = document.getElementById("cy7-pair-line"), s = document.getElementById("cy7-pair-slider");
  if (!cp || !line || !s) return;
  function set() { var v = s.value; cp.style.clipPath = "inset(0 0 0 " + v + "%)"; line.style.left = v + "%"; }
  s.addEventListener("input", set);
  set();
})();
</script>

<div class="cy7-metric cy7-marks">
<div>

**The two fins.** On each one I marked where the last ray joins the body. On the fin that is preserved whole I also marked where the first one joins. The separate spines in front of it I did not count as part of the fin.

</div>
<figure><img src="media/cy7-identification/cy7-marks-fins.svg" width="640" height="313" alt="Orange dots with clouds at the rear ends of the two long fins and at the front end of the whole one, with three enlarged views."><figcaption>The three ends visible on the two fins.</figcaption></figure>
</div>

<div class="cy7-metric cy7-marks">
<div>

**The crack.** I put a mark on each piece, where the base of the fin meets the broken edge. This way I measured the two surviving lengths separately and added them up to get [the length of the fin](#cy7-m-fin-base), with extra uncertainty because of the crack.

</div>
<figure><img src="media/cy7-identification/cy7-marks-crack.svg" width="480" height="360" alt="The crack between the two pieces, with an orange dot and a cloud on each side of it."><figcaption>The points where the base of the fin meets the crack, on each piece.</figcaption></figure>
</div>

<div class="cy7-metric cy7-marks">
<div>

**Number of fin rays.** On the fin that is preserved whole I counted the rays on each piece of the rock separately. I counted them at the root, so a ray that forks counts only once. I also left a margin for how many were lost in the break.

</div>
<figure><img src="media/cy7-identification/cy7-marks-rays.svg" width="640" height="265" alt="The whole fin on two pieces, with the counts for each piece, three repeats. Above the front piece 15 · 15 · 16 rays, above the rear piece 6 · 8 · 6."><figcaption>The rays I counted on each piece, the first, second and third time.</figcaption></figure>
</div>

<div class="cy7-metric cy7-marks">
<div>

**The tail stalk.** I marked the upper and lower outline of the body, from the end of the dorsal and anal fin to where the tail fin begins. I did this to find [the height of the stalk at its narrowest point (h)](#cy7-stalk).

</div>
<figure><img src="media/cy7-identification/cy7-marks-stalk.svg" width="560" height="498" alt="The two sides of the tail stalk of CY_7 in purple, with a purple band around them for the error."><figcaption>The two sides of the stalk.</figcaption></figure>
</div>

**The tail fin.** Here I marked three things:

<div class="cy7-metric cy7-marks">
<div>

The roots of the two middle rays, one from the upper half and one from the lower. Their midpoint, **B**, is used for [the length of the stalk](#cy7-m-stalk-length).

</div>
<figure><img src="media/cy7-identification/cy7-marks-tail-base.svg" width="480" height="349" alt="The base of the tail fin of CY_7 with two light-blue dots and long narrow error clouds around them, joined by a line. A white dot in the middle of the line is B."><figcaption>The roots of the middle rays, in light blue, and B, between them.</figcaption></figure>
</div>

<div class="cy7-metric cy7-marks">
<div>

The outline of the fin, to get [its height (H)](#cy7-m-tail-height) and [its area (A)](#cy7-m-tail-aspect).

</div>
<figure><img src="media/cy7-identification/cy7-marks-tail-outline.svg" width="600" height="565" alt="The tail fin of CY_7 with a light-blue outline and a light-blue error band around it, wider at the middle of the fork."><figcaption>The outline of the tail fin. How deep the fork goes is not entirely clear on the fossil, so the error at that point is large.</figcaption></figure>
</div>

<div class="cy7-metric cy7-marks">
<div>

The root and the tip of the longest ray.

</div>
<figure><img src="media/cy7-identification/cy7-marks-tail-ray.svg" width="600" height="565" alt="Three yellow lines on the tail fin: two lie on top of each other up to the tip of the upper half and the third runs to the tip of the lower half."><figcaption>The longest ray, as I marked it each time. Twice it was the same one; the third time I picked a different one.</figcaption></figure>
</div>

### X-rays

To see which of the candidate families CY_7 resembles, we have to measure the same things on fish whose identity we already know. An X-ray of a living species shows its exact skeleton, and around it, more faintly, the outline of the flesh.

#### Where they come from

For comparison I used X-rays of 114 fish from 74 known species, in ten of the families in the [table](#cy7-family-table) (marked <span class="cy7-xray">●</span>).

The X-rays come from the [Smithsonian Institution](https://collections.nmnh.si.edu/search/fishes/), the [California Academy of Sciences](https://www.calacademy.org/scientists/ichthyology), the [Natural History Museum, London](https://www.nhm.ac.uk/our-science/services/collections/zoology/fish.html) and the [Harvard Museum of Comparative Zoology](https://mcz.harvard.edu/ichthyology).

<details class="cy7-notes">
  <summary>How many fish and how many species represented each family?</summary>
  <table class="cy7-measurements">
    <thead><tr><th scope="col">Family</th><th scope="col">Fish</th><th scope="col">Species</th></tr></thead>
    <tbody>
      <tr><th scope="row">Carangidae</th><td>19</td><td>19</td></tr>
      <tr><th scope="row">Gempylidae</th><td>10</td><td>8</td></tr>
      <tr><th scope="row">Nomeidae</th><td>11</td><td>4</td></tr>
      <tr><th scope="row">Pomatomidae</th><td>5</td><td>1</td></tr>
      <tr><th scope="row">Sparidae</th><td>26</td><td>18</td></tr>
      <tr><th scope="row">Stromateidae</th><td>11</td><td>6</td></tr>
      <tr><th scope="row">Centrolophidae</th><td>16</td><td>8</td></tr>
      <tr><th scope="row">Bramidae</th><td>4</td><td>3</td></tr>
      <tr><th scope="row">Polymixiidae</th><td>5</td><td>4</td></tr>
      <tr><th scope="row">Zeidae</th><td>7</td><td>3</td></tr>
    </tbody>
  </table>
</details>

#### The marks

I had to repeat on the X-rays the same marks and measurements I took from the fossil. I had the computer automate the marking to save myself some work. Then I sat down, checked them all one by one and fixed whatever needed fixing. It found the joints of the vertebrae very well. Other things, like the outline of the stalk or of the tail fin, it often got wrong, and they needed quite a bit of fixing.

Where the tail fin was not spread open enough for its height and area to show properly, I left that measurement blank.

<figure id="photo-xray-marks">
  <img src="media/cy7-identification/cy7-xray-landmarks.svg" width="585" height="354" alt="X-ray of a Florida pompano. The diamonds show where the base of the anal (bottom) and dorsal (top) fin starts and ends. The white dots show the joints of the backbone and T its end. The outline of the stalk is in purple and that of the tail fin in light blue. The light-blue dots show the roots of the middle rays of the tail fin and the yellow line the longest ray.">
  <figcaption>X-ray of a Florida pompano (<i>Trachinotus carolinus</i>) from the <a href="https://www.gbif.org/occurrence/473199001">California Academy of Sciences</a>, with my own marks. In orange, where the base of the anal (bottom) and dorsal (top) fin starts and ends. The white dots show the joints of the backbone and T its end. The outline of the stalk is in purple and that of the tail fin in light blue. The light-blue dots show the roots of the middle rays of the tail fin and the yellow line the longest ray.</figcaption>
</figure>

## Analysis

### The vertebrae of the fossil

I counted the vertebrae from the tail towards the head, starting with the half vertebra that ends at T. In total I counted 16 vertebrae. The fossil is broken into two pieces. The crack cuts the seventh vertebra in two, and the sixteenth is broken too.

I marked the joints of the vertebrae to work out the length of each vertebra, which is the distance between two neighbouring marks on the same piece (I left out the 7th and the 16th).

<span id="cy7-vertebrae">To see how their length changes along the body, I took vertebrae 2–6 and 8–15 separately. The split is there because the seventh vertebra is broken in the middle. I left out the first vertebra, because it is usually quite a bit shorter. In each group I put the lengths in order and took the middle one (the median). If there were two in the middle, I took their average.</span>

### How I measured the height of the tail stalk

One of the measures ichthyologists use to compare fish is the height of the tail stalk, that is the distance from its upper to its lower side. Since the height can change along the stalk, to make this measure well defined we take the smallest distance ([MorFishJ](https://mattiaghilardi.github.io/MorFishJ_manual/main_traits.html#:~:text=narrowest%20point%20of%20the%20caudal%20peduncle)).

The narrowest point of the stalk is hard to find by eye. So I put several marks along the two sides of the stalk and joined the marks on each side with straight lines. The computer measured the distance from one side to the other at about 400 places.

These distances are measured at right angles to the backbone, so I also had to choose an axis. I chose the straight line joining T with the fourth joint. To also have the uncertainty of the measure, I worked out the height of the stalk four more times, using as an alternative axis the line joining T with the second, the third, the fifth and the sixth joint.

There were other measures affected by the choice of axis, so I did the same there too. These were the length of the stalk, the height of the tail fin and the angles of the axis with the fins. How much they change between the different axes also went into the error of each measure, both for CY_7 and for the fish on the X-rays.

<figure id="cy7-stalk">
  <img src="media/cy7-identification/cy7-stalk.svg" width="560" height="511" alt="The stalk of CY_7 in photo 2 with the marks of the first reading. The two sides of the stalk are in purple. The white dots are the joints of the backbone, T its end and 4 the fourth joint. The white line through T and 4 is the axis. The faint white lines are some of the distances the computer measured at right angles to the axis. The line h shows the height at the narrowest point of the stalk.">
  <figcaption>The tail stalk in photo 2, with the marks of the first reading. The two sides of the stalk are in purple. The white dots are the joints of the backbone and T its end. The axis is the line joining T with the fourth joint (4). The faint lines show some of the distances from one side to the other, at right angles to the axis. The line h shows the height at the narrowest point of the stalk.</figcaption>
</figure>

### The comparison metrics

To compare fish of different sizes, I need a common unit. CY_7 has no head, so I could not use body length as is usually done. So I divided the lengths by the height of the tail stalk (h) for each fish. Ichthyologists also use ratios with the stalk height, such as the height of the tail fin over the height of the stalk ([Myers et al. 2021](https://onlinelibrary.wiley.com/doi/10.1002/ece3.7871#:~:text=CFd%2FCPd,reduction%20of%20drag)) or the height of the stalk over its length ([Lv et al. 2026](https://zookeys.pensoft.net/article/173139/#:~:text=Caudal%2Dpeduncle%20depth%20%28%25%20caudal%2Dpeduncle%20of%20length%29)). Making it the common unit for all lengths, though, is my own idea.

<div class="cy7-metric" id="cy7-m-stalk-length">
<div>

**The length of the stalk.** How far the rear end of the dorsal and of the anal fin is from point B, along the axis of the backbone. The axis is the line from T to the fourth joint.

<div class="cy7-formula"><math display="block"><mrow><mfrac><msub><mi>ℓ</mi><mi>d</mi></msub><mi>h</mi></mfrac><mo separator="true">,</mo><mspace width="1.5em"/><mfrac><msub><mi>ℓ</mi><mi>a</mi></msub><mi>h</mi></mfrac></mrow></math></div>

</div>
<figure><img src="media/cy7-identification/cy7-metric-stalk-length-en.svg" width="480" height="408" alt="Two measures of the stalk with arrows: from the end of the dorsal and from the end of the anal fin to B, along the axis."></figure>
</div>

<div class="cy7-metric" id="cy7-m-fin-angle">
<div>

**The angle the fins make with the tail.** I measured the angle between the axis and the line from T to the rear end of each fin.

<div class="cy7-formula"><math display="block"><mrow><msub><mi>θ</mi><mi>d</mi></msub><mo separator="true">,</mo><mspace width="1.5em"/><msub><mi>θ</mi><mi>a</mi></msub></mrow></math></div>

</div>
<figure><img src="media/cy7-identification/cy7-metric-fin-angle-en.svg" width="280" height="260" alt="Two lines from T to the end of the dorsal and of the anal fin, with their angle to the axis marked."></figure>
</div>

<div class="cy7-metric" id="cy7-m-fin-base">
<div>

**The base of the dorsal and anal fin.** I measured the length of the straight line joining the two ends of each fin, from the root of the first to the root of the last ray (or spine). I divided it by the height of the stalk ([Nagao, base length](https://www.nagaofoundation.or.jp/publication/documents/Indochinese%20Mekong/09_Methods%20for%20counts%20and%20measurements.pdf)).

<div class="cy7-formula"><math display="block"><mrow><mfrac><mi>b</mi><mi>h</mi></mfrac></mrow></math></div>

</div>
<figure><img src="media/cy7-identification/cy7-metric-fin-base-en.svg" width="480" height="278" alt="The bases of the dorsal and anal fin marked."></figure>
</div>

<div class="cy7-metric" id="cy7-m-soft-rays">
<div>

**The soft rays.** Here I did not take measurements from the X-rays. Instead I used the published counts for each species, separately for the dorsal and the anal fin. Where the sources gave a range, I took its midpoint and counted the range into the uncertainty. For three species I found no count and left the measure blank.

</div>
<figure><a href="https://www.researchgate.net/figure/Rays-of-the-anal-fin-Note-In-this-image-we-can-see-three-spines-and-five-soft-rays-on_fig10_319275806" target="_blank" rel="noopener"><img src="https://www.researchgate.net/profile/Rebeca-Rodriguez-Mendoza-2/publication/319275806/figure/fig10/AS:667626678259720@1536186012485/Rays-of-the-anal-fin-Note-In-this-image-we-can-see-three-spines-and-five-soft-rays-on.png" alt="Rays of the anal fin. Note: In this image, we can see three spines and five soft rays on the anal fin. The last ray (in the oval) is bifurcated only at its tip, and it is counted as a single ray"/></a><figcaption>Contrast between spines and soft rays - Rodríguez-Mendoza, 2013, <a href="https://www.researchgate.net/publication/319275806">Population structure of the bluemouth, <i>Helicolenus dactylopterus</i> (Teleostei: Sebastidae), in the Northeast Atlantic and Mediterranean using geometric morphometric techniques</a></figcaption></figure>
</div>

<div class="cy7-metric" id="cy7-m-tail-height">
<div>

**The height of the tail fin.** I measured it from the top to the bottom end of the outline, at right angles to the axis. I divided it by the height of the stalk ([fin height over stalk height, Myers et al. 2021, table 1](https://onlinelibrary.wiley.com/doi/10.1002/ece3.7871#:~:text=CFd%2FCPd,reduction%20of%20drag)).

<div class="cy7-formula"><math display="block"><mrow><mfrac><mi>H</mi><mi>h</mi></mfrac></mrow></math></div>

</div>
<figure><img src="media/cy7-identification/cy7-metric-tail-height-en.svg" width="400" height="245" alt="The height of the tail fin, at right angles to the axis."></figure>
</div>

<div class="cy7-metric" id="cy7-m-longest-ray">
<div>

**The longest ray of the tail fin.** I marked the root and the tip of the fin ray that looked longest to me. I divided it by the height of the stalk.

<div class="cy7-formula"><math display="block"><mrow><mfrac><mi>r</mi><mi>h</mi></mfrac></mrow></math></div>

</div>
<figure><img src="media/cy7-identification/cy7-metric-longest-ray-en.svg" width="400" height="245" alt="The longest ray of the tail fin marked from its root to its tip."></figure>
</div>

<div class="cy7-metric" id="cy7-m-tail-aspect">
<div>

**Proportions of the tail fin.** I divided the square of the height of the fin by its area ([Pauly 1989](https://www.seaaroundus.org/doc/Researcher%2BPublications/dpauly/PDF/1989/Other/ASimpleIndexOfMetabolicLevelOfFishes.pdf)).

<div class="cy7-formula"><math display="block"><mrow><mfrac><msup><mi>H</mi><mn>2</mn></msup><mi>A</mi></mfrac></mrow></math></div>

</div>
<figure><img src="media/cy7-identification/cy7-metric-tail-aspect-en.svg" width="400" height="245" alt="The area of the tail fin shaded and its height, with the ratio height² over area."></figure>
</div>

<div class="cy7-metric" id="cy7-m-depth-vertebra">
<div>

**The height of the stalk, measured in vertebrae.** To compare the thickness of the stalk itself, I divided its height by the median length of vertebrae 2–6 ([The vertebrae of the fossil](#cy7-vertebrae)). The height is an established measure, but dividing by the length of a vertebra is my own idea.

<div class="cy7-formula"><math display="block"><mrow><mfrac><mi>h</mi><mi>v</mi></mfrac><mo separator="true">,</mo><mspace width="1.5em"/><mi>v</mi><mo>=</mo><mi mathvariant="normal">median</mi><mo>(</mo><msub><mi>λ</mi><mn>2</mn></msub><mo>,</mo><mo>…</mo><mo>,</mo><msub><mi>λ</mi><mn>6</mn></msub><mo>)</mo></mrow></math></div>

</div>
<figure><img src="media/cy7-identification/cy7-metric-depth-vertebra-en.svg" width="330" height="232" alt="The stalk with its narrowest height and vertebrae 2–6."></figure>
</div>

<div class="cy7-metric" id="cy7-m-taper">
<div>

**The ratio of front to rear vertebrae.** I divided the median length of vertebrae 8–15 by that of 2–6 ([The vertebrae of the fossil](#cy7-vertebrae)). How the length of the vertebrae changes near the tail can differ with the way the fish swims ([Motani & Shimada 2023](https://www.nature.com/articles/s41598-023-41812-z#:~:text=All%20four%20clades%20share%20a%20common%20pattern,decelerates%20at%20the%20onset%20of%20the%20fin&text=Sharks%20other%20than%20lamnids%20do%20not%20exhibit,decreases%20gradually%20through%20the%20tail)), so it can help identify the fossil.

<div class="cy7-formula"><math display="block"><mrow><mfrac><mrow><mi mathvariant="normal">median</mi><mo>(</mo><msub><mi>λ</mi><mn>8</mn></msub><mo>,</mo><mo>…</mo><mo>,</mo><msub><mi>λ</mi><mn>15</mn></msub><mo>)</mo></mrow><mrow><mi mathvariant="normal">median</mi><mo>(</mo><msub><mi>λ</mi><mn>2</mn></msub><mo>,</mo><mo>…</mo><mo>,</mo><msub><mi>λ</mi><mn>6</mn></msub><mo>)</mo></mrow></mfrac></mrow></math></div>

</div>
<figure><img src="media/cy7-identification/cy7-metric-taper-en.svg" width="480" height="296" alt="Vertebrae 1–15 from the tail towards the head; 2–6 and 8–15 in different colours, 1 and 7 left out."></figure>
</div>


### Errors in the measurements

For CY_7 the error comes from the three separate markings. For the X-rays, I picked 15 of the 114 fish at random and marked them again, without looking at the first marks. That gave me two measurements of the same thing, from which I estimated the error roughly.



<details class="cy7-notes">
  <summary>The error of each metric on the known fish</summary>

  For each pair of measurements I took their difference. The estimate of the error of a single marking comes from the squares of the differences. I take their average, divide it by two and take the square root[^tem]. For the ratios I worked with their natural logarithms[^log]. For the angles the numbers are degrees, because an angle can be zero or negative, and such numbers have no logarithm.

  <table class="cy7-measurements">
    <thead><tr><th scope="col">Metric</th><th scope="col">Pairs</th><th scope="col">Error</th></tr></thead>
    <tbody>
      <tr><th scope="row">Stalk length / stalk height, from the anal</th><td>15</td><td>±5%</td></tr>
      <tr><th scope="row">Stalk length / stalk height, from the dorsal</th><td>15</td><td>±18%</td></tr>
      <tr><th scope="row">Anal base / stalk height</th><td>15</td><td>±9%</td></tr>
      <tr><th scope="row">Dorsal base / stalk height</th><td>15</td><td>±18%</td></tr>
      <tr><th scope="row">Longest tail-fin ray / stalk height</th><td>12</td><td>±6%</td></tr>
      <tr><th scope="row">Tail-fin height² / area</th><td>10</td><td>±3%</td></tr>
      <tr><th scope="row">Tail-fin height / stalk height</th><td>10</td><td>±4%</td></tr>
      <tr><th scope="row">Stalk height / vertebra length</th><td>15</td><td>±4%</td></tr>
      <tr><th scope="row">Length of vertebrae 8–15 / 2–6</th><td>15</td><td>±4%</td></tr>
      <tr><th scope="row">Angle at the end of the anal</th><td>15</td><td>±1.0°</td></tr>
      <tr><th scope="row">Angle at the end of the dorsal</th><td>15</td><td>±2.8°</td></tr>
    </tbody>
  </table>
</details>

<details class="cy7-notes">
  <summary>The error of each metric on CY_7</summary>

  The average of the three markings and their error. For the rays I give the whole range, counting also those that may have been lost in the break.

  <table class="cy7-measurements">
    <thead><tr><th scope="col">Metric</th><th scope="col">CY_7</th><th scope="col">Error</th></tr></thead>
    <tbody>
      <tr><th scope="row">Stalk length / stalk height, from the whole fin</th><td><b>1.64</b></td><td>±9%</td></tr>
      <tr><th scope="row">Stalk length / stalk height, from the other fin</th><td><b>1.72</b></td><td>±14%</td></tr>
      <tr><th scope="row">Base of the whole fin / stalk height</th><td><b>5.07</b></td><td>±2%</td></tr>
      <tr><th scope="row">Longest tail-fin ray / stalk height</th><td><b>3.39</b></td><td>±10%</td></tr>
      <tr><th scope="row">Tail-fin height² / area</th><td><b>2.38</b></td><td>±7%</td></tr>
      <tr><th scope="row">Tail-fin height / stalk height</th><td><b>3.76</b></td><td>±1%</td></tr>
      <tr><th scope="row">Stalk height / vertebra length</th><td><b>1.86</b></td><td>±7%</td></tr>
      <tr><th scope="row">Length of vertebrae 8–15 / 2–6</th><td><b>0.78</b></td><td>±5%</td></tr>
      <tr><th scope="row">Angle at the end of the whole fin</th><td><b>22.4°</b></td><td>±3.2°</td></tr>
      <tr><th scope="row">Angle at the end of the other fin</th><td><b>31.1°</b></td><td>±2.6°</td></tr>
      <tr><th scope="row">Soft rays of the whole fin</th><td><b>21–26</b></td><td>–</td></tr>
    </tbody>
  </table>
</details>

[^tem]: This is called the technical error of measurement ([Perini et al. 2005](https://www.scielo.br/j/rbme/a/QvRGJGxRTYJKhSPNMxRk7KQ/?lang=en#:~:text=technical%20error%20of%20measurement%20%28TEM%29)). The "divide by two" is because each difference contains the error of both markings. What remains is the error of a single marking, in the same unit as the measure.

[^log]: The difference of two logarithms is almost the difference in % ([Törnqvist et al. 1985](https://doi.org/10.1080/00031305.1985.10479385)): 0.050 is about 5%, and that is how I write it in the tables (this holds best for small errors. For the largest error in the table (18%), the real range is about +19% / -16%). The logarithm is also consistent if a ratio is written the other way round (a/b instead of b/a); the difference stays the same, only the sign changes.

### How I compared them

I took the average of the fish of each species. Then, for each family, I took the average of its species. For the fish I want to identify, I look at which families' metrics fall closest to its own.

The differences in each metric do not all count the same. A difference counts for less if:
- the species of the same family differ a lot in that metric,
- the fish of the same species differ a lot,
- or the metric itself has a large error.

Some measurements affect several metrics. For example, all the lengths I divided by the height of the stalk depend on that same height. This means that in a species with a slender stalk, all these ratios come out large together. If I counted each metric separately, I would be counting the same difference many times. For this reason the calculation includes the covariance (how much the metrics change together) within the families, so that shared differences are not counted more than once. This is <span id="cy7-mahalanobis">the Mahalanobis distance</span> ([Wikipedia](https://en.wikipedia.org/wiki/Mahalanobis_distance#:~:text=The%20Mahalanobis%20distance%20is%20a%20measure,probability%20distribution%20D), [Mahalanobis 1936](https://insa.nic.in/writereaddata/UpLoadedFiles/PINSA/Vol02_1936_1_Art05.pdf)).

Where a metric was missing on an X-ray (for example the tail fin was folded, or I found no ray count), that metric was left out of the average for its species. If a metric was missing for a whole species, the species was left out of the average of its family for that metric. No metric was missing for a whole family.

For metrics missing from the fossil (e.g. the lower/upper fin depending on the orientation), the comparison with each family was done without them.

### Test with known fish

First I tested the model on fish from the X-rays whose family I already knew, following this procedure:
1. For each species, I removed all its fish from the data.
1. I worked out the family averages again from the remaining species.
1. I then ran the model on the species under test and looked at how close it fell to its own family compared with the others.[^dist01]
1. On CY_7 only one fin is preserved whole, and I cannot count its rays exactly. So for the species under test I kept the rays of only the dorsal or only the anal fin, and changed their number at random, usually by up to one and a half rays, up or down. I did this 20 times and took the average.

I did this for 73 of the 74 species. The family Pomatomidae has just one species. Had I removed it, I would have had no other Pomatomidae to compare with.

<figure id="cy7-known-fish-test">
  <img src="media/cy7-identification/cy7-known-fish-test-en.svg" width="520" height="266" alt="How often the model found the right family for a &quot;hidden&quot; species, with the rays of only one fin as on CY_7. 60-61 times out of 73 it put the right family first, and 70-71 times the right family was in the top three.">
  <figcaption>How often the model found the right family for a "hidden" species, with the rays of only one fin as on CY_7. 60-61 times out of 73 it put the right family first, and 70-71 times the right family was in the top three.</figcaption>
</figure>

This shows that the families separate quite well with these 11 metrics.

I also tried hiding whole families of fish. Most of the time, the fish did not come out far enough from the wrong families to conclude that the right family was missing. If the fossil belongs to a family outside the ten, one of the ten will still come first.

[^dist01]: To compare distances fairly between vectors with different numbers of dimensions, all distances were turned into a number from 0 to 1: how unusual the fish is for the family. 0 means very close, 1 very far (details here[^score]).

# Results

## What does CY_7 look like?

<figure id="cy7-ranking">
  <img src="media/cy7-identification/cy7-ranking-en.svg" width="640" height="434" alt="Dot plot of the distance score from CY_7 to ten families. Carangidae 0.19 back up and 0.12 back down; Pomatomidae 0.76 and 0.65; Gempylidae 0.90 and 0.90; Centrolophidae 0.90 and 0.81; the other six 0.97 to 1.00.">
  <figcaption>How far CY_7 sits from each family, using all metrics and their errors. 0: CY_7 looks like a typical member of the family. 1: CY_7 looks nothing like the family.</figcaption>
</figure>

Carangidae come first in both orientations: 0.19 with the back up, 0.12 with the back down. Next come Pomatomidae at 0.76 and 0.65, then Centrolophidae at 0.90 and 0.81 and Gempylidae at 0.90 and 0.90. The other six families sit at 0.97 or more. The score is not a probability; it says how unusual CY_7 would be as a member of each family.[^score]

[^score]: The score is the share of a family's fish expected to sit closer to the family's average than CY_7 does. It comes from the family's average and how much its species vary ([chi-square distribution](https://en.wikipedia.org/wiki/Chi-squared_distribution#:~:text=is%20distributed%20according%20to%20the%20chi%2Dsquared%20distribution%20with%20k%20degrees%20of%20freedom)). So 0.90 means about 9 in 10 of the family's fish should look more typical than CY_7, and 1 means practically all of them.

## Projected on a map

The figure below shows a projection of the 11-D space, where the fish were compared, onto a 2-D plane. It puts the 74 reference species and CY_7 into one picture, using principal component analysis ([PCA](https://en.wikipedia.org/wiki/Principal_component_analysis#:~:text=Principal%20component%20analysis%20%28PCA%29%20is%20a%20linear%20dimensionality%20reduction%20technique)). Each dot is the average of one species. The metrics are scaled as in the ranking ([the Mahalanobis distance above](#cy7-mahalanobis)), so an equal distance on the map means an equally large difference. To produce the map, missing values were filled with their family's average.

<figure id="cy7-pca">
  <img src="media/cy7-identification/cy7-pca-en.svg" width="760" height="450" alt="Two scatter plots, back up and back down, of 74 fish species coloured by family. Most Carangidae sit together at the bottom, the other families overlap above them. CY_7 lies among Carangidae, near their average, in both plots, and the three days' readings fall close together.">
  <figcaption>CY_7 among the 74 reference species, with the fish back up and back down. Rings are family averages. The hollow diamonds show where the three individual measurements of CY_7 fall, the solid diamond shows their average.</figcaption>
</figure>

Most of the Carangidae form their own group at the bottom of the map. The other families overlap more. CY_7 falls among Carangidae, near their average, whichever way up the fish lies. The three separate readings land close together.

## How certain is this?

On the 73 known species, with one fin's ray count as on CY_7, the right family came first 60-61 times and in the top three 70-71 times ([test on known fish](#cy7-known-fish-test)). When the top family led the next one by 0.5 units or more, as the Carangidae do for CY_7, it was right ~97% of the time.

There are two obvious limitations to the whole approach:
- With only a few species to represent a family, it is harder to judge how well CY_7 fits. I had only three species each of Bramidae and Zeidae, and Pomatomidae have just one living species (*Pomatomus saltatrix*).
- Only the ten families that were in the dataset can be in the results; if CY_7 belongs to another family, one of the ten will still come first.

# Discussion

## Comparison with the trait table

In the [trait table](#cy7-family-table), I compared the families using only what I could see in the photos. How well do the measurements agree with that first assessment?

- The measurements put **Carangidae** first in both orientations, with a slightly closer fit when the back is down (0.12 versus 0.19). In that position, though, the fossil would have at least three separate spines in front of the anal fin. Carangids have at most two there, so the spines favour a carangid lying **back up**.
- **Pomatomidae** also fit with the back up and come second (0.76).
- **Gempylidae** fit with the back up, tying for third with Centrolophidae (0.90).
- **Nomeidae** fit with the back up and maybe with the back down, but score 0.98 to 0.99. Their proportions are unlike CY_7's.
- **Sparidae** may fit with the back down, but score 1.00 in both orientations. Their proportions are unlike CY_7's.
- **Centrolophidae**, despite having been ruled out based on visible traits, tie for third with the back up and are third with the back down.

## Size

### The 2-euro coin for scale

The comparison with the other fish uses only ratios, so it needs no scale. To say how big CY_7 was, though, I need millimetres, and for that there is the 2-euro coin in photo 2. The coin is 25.75 mm across ([ECB](https://www.ecb.europa.eu/euro/coins/common/html/index.en.html#:~:text=Diameter%20%28mm%29%3A%2025.75)). In the photo it spans about 500 pixels from side to side and 487 from top to bottom, so the millimetres can be off by 2-3%. I use the first: 1 mm is 19.4 pixels.

$$
\ell_{\text{mm}} = \frac{\ell_{\text{px}}}{19.4}
$$

<figure id="cy7-coin">
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="2570 1080 890 650" width="445" style="max-width: 100%; height: auto; display: block; margin-inline: auto" role="img" aria-labelledby="cy7-coin-title">
    <title id="cy7-coin-title">The 2-euro coin on the rock, with a line from one edge of the coin to the other.</title>
    <image href="/images/cy_collection/sample7/U7_2.jpg" width="4032" height="2268"/>
    <defs><path id="cy7-coin-diameter" d="M2779 1410 H3276 M2779 1398 V1422 M3276 1398 V1422"/></defs>
    <g fill="none">
      <use href="#cy7-coin-diameter" stroke="#251e16" stroke-width="9"/>
      <use href="#cy7-coin-diameter" stroke="white" stroke-width="4"/>
    </g>
  </svg>
  <figcaption>The 2-euro coin in photo 2. The line shows the diameter I use for the scale.</figcaption>
</figure>

### The whole fish

<span id="cy7-size"></span>What is left of CY_7 measures about 7.6 cm, from the first vertebra I marked to the tip of the tail. The head and the front of the body are missing, so I estimated them from the known fish. On each X-ray I marked the tip of the snout (the computer made a first guess, which I checked) and measured the standard length, from the snout to T. Then every length I measured on both CY_7 and that fish (the last 15 vertebrae, the height and length of the stalk, the base of the fin, the longest ray and the height of the tail fin) gives the standard length CY_7 would have with that fish's proportions. I took the average of these for each fish.

With the proportions of a carangid, CY_7 comes out at about 10 cm without the tail fin, or about 12.5 cm with it. Most other families give about the same, 8 to 10.6 cm. Only Gempylidae give a bigger fish, about 14 cm. So whatever its family, CY_7 was a fish of about 10 cm.

<figure id="cy7-recon" class="cy7-pair">
  <div style="position:relative;max-width:1600px;aspect-ratio:1600/499;overflow:hidden;border-radius:8px;background:#272218">
    <img src="media/cy7-identification/cy7-recon-fossil.jpg" width="1600" height="499" alt="CY_7 on the rock, without a head." style="position:absolute;inset:0;width:100%;height:100%;display:block">
    <img id="cy7-recon-drawing" src="media/cy7-identification/cy7-recon-outline.svg" width="1600" height="499" alt="CY_7 with a white outline drawn over it: the whole fish as a carangid, with the missing head and front of the body added beyond the edge of the rock." style="position:absolute;inset:0;width:100%;height:100%;display:block;clip-path:inset(0 0 0 50%)">
    <div id="cy7-recon-line" aria-hidden="true" style="position:absolute;top:0;bottom:0;left:50%;width:2px;margin-left:-1px;background:#faf4e5;box-shadow:0 0 4px rgba(0,0,0,.6)"></div>
  </div>
  <label style="display:flex;align-items:center;gap:8px;margin-top:8px">Reconstruction <input id="cy7-recon-slider" type="range" min="0" max="100" value="50" style="flex:1;min-width:0" aria-label="Drag the slider to compare the fossil with the reconstruction."> Fossil</label>
  <figcaption>CY_7 as a carangid - a possible reconstruction of the whole fish, with the back up. The dashed parts, the head and the front of the body, are guesses.</figcaption>
</figure>

<script>
(function () {
  var d = document.getElementById("cy7-recon-drawing"), line = document.getElementById("cy7-recon-line"), s = document.getElementById("cy7-recon-slider");
  if (!d || !line || !s) return;
  function set() { var v = s.value; d.style.clipPath = "inset(0 0 0 " + v + "%)"; line.style.left = v + "%"; }
  s.addEventListener("input", set);
  set();
})();
</script>

<figure>
  <img src="media/cy7-identification/cy7-live-trachurus-mediterraneus.jpg" width="1600" height="848" alt="A live Mediterranean horse mackerel seen from the side on a dark background, with a long soft dorsal fin and a long anal fin reaching back to a narrow tail stalk, and a forked tail.">
  <figcaption>A living carangid - Mediterranean horse mackerel, with fins similar to those of CY_7. <small>Photo: <a href="https://www.inaturalist.org/observations/135809444">Sylvain Le Bris</a>, <a href="https://creativecommons.org/licenses/by-nc/4.0/">CC BY-NC 4.0</a></small></figcaption>
</figure>

<details class="cy7-notes">
  <summary>Length of CY_7 by family</summary>
  <table class="cy7-measurements">
    <thead><tr><th scope="col">Family</th><th scope="col">Fish</th><th scope="col">Without tail fin (cm)</th><th scope="col">With tail fin (cm)</th></tr></thead>
    <tbody>
      <tr><th scope="row">Zeidae</th><td>7</td><td>8.3 (6.9–12.4)</td><td>10.8 (9.4–14.9)</td></tr>
      <tr><th scope="row">Sparidae</th><td>26</td><td>8.7 (7.7–11.7)</td><td>11.2 (10.2–14.2)</td></tr>
      <tr><th scope="row">Centrolophidae</th><td>16</td><td>9.0 (8.0–11.1)</td><td>11.5 (10.5–13.6)</td></tr>
      <tr><th scope="row">Nomeidae</th><td>11</td><td>9.6 (8.6–11.8)</td><td>12.1 (11.1–14.3)</td></tr>
      <tr><th scope="row">Pomatomidae</th><td>5</td><td>9.8 (9.3–11.1)</td><td>12.3 (11.8–13.6)</td></tr>
      <tr><th scope="row">Carangidae</th><td>18</td><td>9.9 (7.3–16.3)</td><td>12.4 (9.8–18.8)</td></tr>
      <tr><th scope="row">Polymixiidae</th><td>5</td><td>9.9 (9.4–10.7)</td><td>12.4 (11.9–13.2)</td></tr>
      <tr><th scope="row">Bramidae</th><td>4</td><td>10.0 (9.1–11.9)</td><td>12.5 (11.6–14.4)</td></tr>
      <tr><th scope="row">Stromateidae</th><td>11</td><td>10.6 (7.2–14.2)</td><td>13.1 (9.7–16.7)</td></tr>
      <tr><th scope="row">Gempylidae</th><td>10</td><td>14.4 (12.3–29.1)</td><td>16.9 (14.8–31.6)</td></tr>
    </tbody>
  </table>
  <p>The middle value of all the known fish of each family, with the smallest and largest in brackets, with the back up. With the back down, no family changes by more than 1.5 cm. One <i>Carangoides armatus</i> was left out, because its head and tail are on two separate X-ray films.</p>
</details>

That is small. Many of the families in the ranking grow much larger ([FAO](https://www.fao.org/4/y4162e/y4162e05.pdf#page=2), [FAO](https://www.fao.org/4/y4162e/y4162e55.pdf)), though some also have species of about 15 cm, such as the round scad ([FAO](https://www.fao.org/4/y4162e/y4162e07.pdf#page=6), p. 1446) and the black snake mackerel ([FAO](https://www.fao.org/4/t0539e/t0539e06.pdf#page=9), p. 32).

Young fish die far more often than adults: in the early stages of life, the death rate of marine fish falls steeply as they grow ([Houde 2008](https://journal.nafo.int/Portals/0/2008-2009/5-houde.pdf#page=7), fig. 5). A small fossil may simply be a young fish.

## The setting

CY_7 comes from the Pakhna Formation at [Alassa](../localities/alassa), laid down in the Middle Miocene in "open-marine to hemi-pelagic" conditions ([Wallaard et al. 2023](https://www.palaeo-electronica.org/content/2023/3953-miocene-decapods-cyprus-anomura#:~:text=indicative%20of%20deposition%20in%20an%20open%2Dmarine%20to%20hemi%2Dpelagic%20environment)). The rock holds animals of the open water: drifting sea snails ([Janssen & Little 2010](https://doi.org/10.1111/j.1475-4983.2010.00993.x)), a paper nautilus ([Martill & Barker 2006](https://clubgeologiqueidf.fr/wp-content/uploads/2021/02/Fossile-dargonaute-sud-de-Chypre.pdf)) and small deep-water fish, mostly lanternfish and codlets, known from their otoliths ([Agathaggelou et al. 2018](https://ipc5.sciencesconf.org/data/IPC5_Abstract_Book.pdf#page=1035)). Fish from shallow water ended up there too. Skeletons of pipefish and sardines have been found at Alassa, along with cutlassfish ([Martill & Barker 2006](https://clubgeologiqueidf.fr/wp-content/uploads/2021/02/Fossile-dargonaute-sud-de-Chypre.pdf#page=2)). Pipefish are "usually limited to shallow water" ([FishBase](https://www.fishbase.se/Summary/FamilySummary.php?ID=258#:~:text=Usually%20limited%20to%20shallow%20water)) and European sardines form schools in coastal waters ([FAO](https://www.fao.org/4/ac482e/AC482E11.pdf#page=6)). So the mud collected fish from many depths, not only those living near the seabed.

I could not find any mention of a carangid found at Alassa so far, but that does not rule them out. [Carangidae](../tree/animalia/chordata/osteichthyes/actinopterygii/carangidae/carangidae) are "fast swimming predators of the waters above the reef and in the open sea" ([FishBase](https://www.fishbase.se/Summary/FamilySummary.php?ID=314#:~:text=Fast%20swimming%20predators%20of%20the%20waters%20above%20the%20reef%20and%20in%20the%20open%20sea)), and one that died above the slope would sink into the same mud. They have also been reported from the Miocene of the Mediterranean.[^pbdb]

<figure>
  <picture>
    <source srcset="media/cy7-identification/webp_dir/cy7-setting-jack.webp 1x" type="image/webp">
    <img src="media/cy7-identification/cy7-setting-jack.jpg" alt="Painting of a grey-green jack with a deeply forked tail, swimming in hazy blue-green water towards a few small silver fish.">
  </picture>
  <figcaption>A jack hunting in a Miocene sea - a possible depiction of CY_7. <small>AI-generated image.</small></figcaption>
</figure>

Of the families that follow in the ranking, Gempylidae and Centrolophidae live in deep water ([FishBase](https://www.fishbase.se/Summary/FamilySummary.php?ID=414#:~:text=Usually%20found%20in%20very%20deep%20waters), [FAO](https://www.fao.org/4/y4162e/y4162e55.pdf)) and suit the setting a little better, while Pomatomidae are coastal ([FAO](https://www.fao.org/4/y4162e/y4162e05.pdf#page=2)). The setting does not decide between any of them.

[^pbdb]: Miocene records in the Paleobiology Database for [Carangidae](https://paleobiodb.org/data1.2/occs/list.txt?base_name=Carangidae&interval=Miocene&loc=POLYGON%28%28-6%2030%2C-6%2037.5%2C-1%2038.5%2C1.5%2042%2C3%2043.2%2C6%2044.6%2C7.5%2045.3%2C9%2045.5%2C13%2045.8%2C14%2045%2C19%2042%2C20%2040%2C26.5%2041%2C36.5%2037.5%2C36.5%2030%2C-6%2030%29%29), [Gempylidae](https://paleobiodb.org/data1.2/occs/list.txt?base_name=Gempylidae&interval=Miocene&loc=POLYGON%28%28-6%2030%2C-6%2037.5%2C-1%2038.5%2C1.5%2042%2C3%2043.2%2C6%2044.6%2C7.5%2045.3%2C9%2045.5%2C13%2045.8%2C14%2045%2C19%2042%2C20%2040%2C26.5%2041%2C36.5%2037.5%2C36.5%2030%2C-6%2030%29%29), [Centrolophidae](https://paleobiodb.org/data1.2/occs/list.txt?base_name=Centrolophidae&interval=Miocene&loc=POLYGON%28%28-6%2030%2C-6%2037.5%2C-1%2038.5%2C1.5%2042%2C3%2043.2%2C6%2044.6%2C7.5%2045.3%2C9%2045.5%2C13%2045.8%2C14%2045%2C19%2042%2C20%2040%2C26.5%2041%2C36.5%2037.5%2C36.5%2030%2C-6%2030%29%29) and [Pomatomidae](https://paleobiodb.org/data1.2/occs/list.txt?base_name=Pomatomidae&interval=Miocene&loc=POLYGON%28%28-6%2030%2C-6%2037.5%2C-1%2038.5%2C1.5%2042%2C3%2043.2%2C6%2044.6%2C7.5%2045.3%2C9%2045.5%2C13%2045.8%2C14%2045%2C19%2042%2C20%2040%2C26.5%2041%2C36.5%2037.5%2C36.5%2030%2C-6%2030%29%29), within a rough outline of the Mediterranean. Pomatomidae have none, but the database holds only [eight records](https://paleobiodb.org/data1.2/occs/list.txt?base_name=Pomatomidae) of the family worldwide, so the gap says little.

# Conclusion

<aside class="cy7-verdict" aria-labelledby="cy7-verdict-name">
  <div class="cy7-verdict-head">
    <img src="media/cy7-identification/silhouettes/Carangidae.svg" alt="" width="120">
    <div>
      <span class="cy7-verdict-kicker">Most likely family</span>
      <strong id="cy7-verdict-name" class="cy7-verdict-name">Carangidae</strong>
      <span class="cy7-verdict-sub">a jack, lying back up</span>
    </div>
  </div>
  <dl class="cy7-verdict-facts">
    <div><dt>0.19</dt><dd>distance from Carangidae, the closest of ten families</dd></div>
    <div><dt>~12.5 cm</dt><dd>with the tail fin; a small fish, maybe a young one</dd></div>
    <div><dt>1st?</dt><dd>no carangid reported from Alassa before</dd></div>
  </dl>
  <a class="cy7-verdict-link" href="../tree/animalia/chordata/osteichthyes/actinopterygii/carangidae/carangidae" aria-describedby="cy7-verdict-name">Read more →</a>
</aside>

The fins, the measurements and the setting all allow Carangidae, and the measurements clearly favour them. The lead is large: as a carangid CY_7 would be an ordinary fish, while for six of the ten families it would be very unusual. CY_7 is most likely a carangid lying with its back up. It may be the first carangid reported from Alassa.
