**Data Recovery Learning Roadmap — Beginner to Mastery**

Prepared on 21 December 2026. This is a self-study plan for a CSE graduate who wants to recover data from damaged storage and eventually work in a recovery lab. The stages and checkpoints below are suggested learning goals, not an official qualification or a promise of professional competence.

Start reading and practising together. Use disposable test files and disk images from the beginning. Your existing damaged drive should remain preserved until its symptoms and the value of its data have been assessed separately.

You can develop specialist skills without a master's. Your progress here depends on what you understand, demonstrate, document, and learn through supervised work. A degree or a short course can support that development.

**How to use this plan.** Read the stage map, start at the first stage whose checkpoint you cannot demonstrate, and keep a record using the template near the end. The four core books are B1–B4. The other five are optional references for a gap or a chosen specialisation. You do not need to buy nine books now.

| Stage | Main goal | Main reading | Evidence of progress |
|---|---|---|---|
| 0 — Orientation | Understand recovery, failure types, and preservation | This introduction; current recovery documentation | A written description of a case and its risks |
| 1 — Beginner | Understand Linux and storage basics | B1, selected B2; B5 if needed | Explain the path from a file to its disk blocks |
| 2 — Early practice | Acquire and handle images; recover simple cases | B3; TestDisk/PhotoRec documentation | A repeatable recovery of known test files |
| 3 — Intermediate | Understand filesystem structures and damaged metadata | B4; current filesystem references | Explain why files were found, damaged, or missing |
| 4 — Advanced | Handle harder logical cases, virtual RAID, and validation | Selected B3/B4; tool manuals and specifications | Reproducible case reports and independent checks |
| 5 — Specialisation | Develop depth in HDD hardware, SSD/flash, or complex storage | B6–B8 where relevant; current specialist training | Supervised work in a defined area |
| 6 — Expert practice | Make reliable decisions across varied cases in your specialty | Case records, current manuals, technical literature | Consistent results, clear limits, and peer review |
| 7 — Mastery | Improve methods, teach, and stay current | Continuing study and original case-based work | Reproducible contributions and sound judgment |

The route branches at the specialist stage. A strong RAID specialist and a strong HDD mechanical specialist have different skill sets. You can develop depth in one area while working with other specialists for cases beyond your scope.

**What recovery means.** The usual goal is to get usable files onto healthy storage. Making a drive operate briefly for acquisition does not establish that it is reliable for reuse. Logical corruption affects structures such as partitions or filesystems; physical problems affect the device itself. A case can involve both.

Stop using the original when data loss is discovered. Formatting, partition changes, and unnecessary writes can reduce recovery options. Unusual mechanical noises are a reason to power down and obtain specialist assessment. [Seagate's data-loss guidance](https://www.seagate.com/files/www-content/services-software/en-us/docs/data-loss-faq-tp-638-1-1206us.pdf)

**The book library.** The order below is a learning sequence, not a shopping list. Publisher and author links identify legitimate editions and available samples. Check the current edition, contents, availability, and library access when you reach a book.

| ID | Book and author | Priority and use |
|---|---|---|
| B1 | [The Linux Command Line — William Shotts](https://linuxcommand.org/tlcl.php) | Core. The author offers a free PDF of the Seventh Internet Edition; a third print edition is also listed. Learn the shell, files, permissions, redirection, and scripting basics. |
| B2 | [Operating Systems: Three Easy Pieces — Remzi H. Arpaci-Dusseau and Andrea C. Arpaci-Dusseau](https://pages.cs.wisc.edu/~remzi/OSTEP/) | Core, selected chapters. Free chapter PDFs. Focus on Persistence: I/O, hard disks, RAID, filesystems, journaling, SSDs, and integrity. Use it as a CSE refresher. |
| B3 | [Practical Forensic Imaging: Securing Digital Evidence with Linux Tools — Bruce Nikkel](https://nostarch.com/forensicimaging/) | Core. Paid, with a publisher sample. Published in 2016. Study acquisition planning, image formats, preservation, and image management. Cross-check commands against current manuals. |
| B4 | [File System Forensic Analysis — Brian Carrier](https://www.digital-evidence.org/fsfa/) | Core. Paid. Published in 2005. A detailed reference for partitions and filesystem structures, especially FAT and NTFS. Read relevant sections while analysing images. |
| B5 | [How Linux Works, 3rd Edition — Brian Ward](https://nostarch.com/howlinuxworks3) | Optional bridge. Paid. Useful if using shell commands still feels disconnected from devices, the kernel, and filesystems. Prioritise Chapters 1–4, then shell scripting as needed. |
| B6 | [Practical Electronics for Inventors, 4th Edition — Paul Scherz and Simon Monk](https://www.mheducation.com/highered/mhp/product/practical-electronics-inventors-fourth-edition.html) | Hardware preparation. Paid. Learn components, circuits, power supplies, and measurement. This is general electronics, not a drive-repair manual. |
| B7 | [The Art of Electronics, 3rd Edition — Paul Horowitz and Winfield Hill](https://artofelectronics.net/) | Advanced hardware reference. Paid. Consult selected sections while learning circuit diagnosis with a mentor. Buying or reading the whole book is not an entry requirement. |
| B8 | [Inside Solid State Drives (SSDs), 2nd Edition — edited by Rino Micheloni, Alessia Marelli, and Kam Eshghi](https://link.springer.com/book/10.1007/978-981-13-0599-3) | Optional SSD specialisation. Paid; check university-library access. Published in 2018. Concentrate on architecture, NAND, interfaces, reliability, and wear management. It is conceptual background rather than a current repair recipe. |
| B9 | [Practical Linux Forensics: A Guide for Digital Investigators — Bruce Nikkel](https://nostarch.com/practical-linux-forensics) | Optional investigation branch. Paid. Useful if you also want to interpret Linux systems and user activity after acquisition. It is not required for the physical HDD-recovery route. |

The older books remain useful for specific foundations. B4 does not provide complete coverage of modern filesystems and storage behaviour, and B8 is not a guide to every current SSD controller. Use the official references below when a case depends on details outside their coverage.

**Stage 0 — Orientation: build the right starting habits.** Before studying recovery techniques, distinguish the device, the partitions on it, the filesystem inside a partition, and the files inside that filesystem.

Learn these terms well enough to explain them in plain English: HDD, SSD, SATA, NVMe, USB bridge, sector, logical block address, partition, volume, filesystem, metadata, image, clone, and file carving. Learn the difference between copying visible files and acquiring a sector-by-sector image.

For your own damaged drive, make a note from what you already know: model, capacity, internal/external connection, symptoms, what happened before failure, repairs already attempted, and the most valuable files. Do not reconnect a distressed drive just to complete the note. That case needs its own assessment; the curriculum does not diagnose it.

Set up a learning folder with room for a clean baseline image, a working copy, recovered output, and notes. Small images are enough at first. An uncompressed full-device image can need space close to the source's capacity, plus room for output and working copies. [CGSecurity's imaging guidance](https://www.cgsecurity.org/testdisk_doc/ddrescue.html)

Your checkpoint is a one-page explanation of the layers involved in a sample failure and why you would preserve the original before experimenting.

**Stage 1 — Beginner: become comfortable with Linux and storage.** Read B1 alongside selected Persistence chapters in B2. If the operating-system connections remain unclear, use B5 rather than forcing yourself through unrelated advanced material.

Focus on:

- Finding, copying, comparing, and organising files in the shell.
- Paths, permissions, standard input/output, pipes, and redirection.
- Binary and hexadecimal numbers, byte offsets, little-endian values, and file sizes.
- The relationship between logical sectors, filesystem blocks or clusters, and file contents.
- MBR and GPT at an introductory level, followed by FAT32, NTFS, and exFAT.
- The difference between a filesystem problem and a device that cannot reliably return data.

Use a Linux virtual machine for file and image exercises. Keep its virtual disks separate from anything holding valuable data. Physical-device access and USB passthrough are later setup skills; a VM exercise does not establish that you can safely attach a failing drive.

Make a small collection of files you own: text, photographs, documents, an archive, and a few binary files. Record filenames, sizes, and SHA-256 hashes as your known baseline. These hashes will later help check whether recovered test files match their originals.

Inspect copies of several files in a hex viewer. Find recognisable headers and observe that different extensions do not by themselves prove different contents. Use read-only viewing while learning.

Move on when you can explain where a file's bytes are stored, why deleting a filename can differ from overwriting its contents, and why recoverability varies by device and filesystem. Do not assume deletion on an SSD behaves like deletion in an ordinary HDD-style practice image.

**Stage 2 — Early practice: learn image handling and simple recovery.** Read the acquisition and image-management parts of B3. Keep the [TestDisk/PhotoRec documentation](https://www.cgsecurity.org/testdisk_doc/) and its [disk-image instructions](https://www.cgsecurity.org/testdisk_doc/running.html) beside you.

Build your first practice case using an image file, for example a small FAT32 volume. Put your known test files into it, save the baseline, and perform every experiment on a separate working copy. Put recovered output outside that copy.

Work through these exercises one at a time:

1. Recover a deliberately deleted test file whose data has not been deliberately overwritten.
2. Compare filesystem-based recovery with PhotoRec's signature-based carving on the same case.
3. Change partition metadata in a disposable copy and investigate the lost partition. Preserve the baseline so the exercise is reversible.
4. Read and copy files from a healthy image, then document precisely which source and destination were used.
5. Practise an interrupted and resumed acquisition using ordinary test files as inputs. Learn the purpose of the ddrescue mapfile before using physical devices.

PhotoRec can recover file contents without restoring the original names and folder hierarchy. A useful exercise is to describe that trade-off using your own results. [PhotoRec's recovery documentation](https://www.cgsecurity.org/testdisk_doc/photorec.html)

Verify recovered test files against their baseline hashes and open or parse them. A filename appearing in a tool's results is not enough to establish that the file is intact. Keep missing, partial, corrupt, and verified files as separate outcomes in your report.

Move on when you can reproduce these exercises, preserve the baseline, identify every input/output, and explain differences between the two recovery methods. This is a good point to start looking for observation or trainee opportunities at a lab.

**Stage 3 — Intermediate: understand what recovery software is interpreting.** Use B4 as a working reference. Start with partition structures and FAT, then work into NTFS. You can add exFAT through [Microsoft's specification](https://learn.microsoft.com/en-us/windows/win32/fileio/exfat-specification), and Linux filesystems through the [kernel's ext4 documentation](https://docs.kernel.org/filesystems/ext4/index.html).

Study how directory entries, allocation structures, file records, and extents connect metadata to file contents. Learn what fragmentation, partial overwriting, and missing metadata do to recovery. Introduce filesystem features such as sparse or compressed files only after simpler examples make sense.

Use [The Sleuth Kit](https://www.sleuthkit.org/sleuthkit/) to inspect volume and filesystem data in images. Compare its observations with a hex viewer and one recovery application. Tools can agree on a result because they interpret similar structures, so also check against your known test data.

Create a small case collection. Suggested cases include deleted files, a lost partition entry, a damaged boot region in a copy, a fragmented file, a partially overwritten test file, and a truncated image. Change one condition at a time and record exactly what you changed. Do not damage hardware to create these cases.

Write a small read-only Python program for one narrow task, such as reading a partition entry or listing simple FAT directory entries from your own image. Include boundary checks and compare its output against a documented structure and another tool. The goal is understanding the data, not replacing mature recovery software.

Add suitable documented exercises from [NIST's Computer Forensic Reference Data Sets](https://www.nist.gov/programs-projects/computer-forensic-reference-data-sets). Choose small datasets with clear expected contents and read each dataset's documentation before using it.

Move on when you can point to the metadata or byte ranges supporting your conclusion, explain a carving failure on a fragmented example, and produce several case reports that another learner can reproduce. Around ten varied, documented practice cases is a useful personal target, not a professional certification threshold.

**Stage 4 — Advanced: combine methods and validate difficult logical cases.** Return to relevant parts of B3 and B4 as needed. At this stage, current manuals and specifications become central reading.

Choose one additional application to learn in depth. Two examples are [DMDE](https://dmde.com/manual/datarecovery.html) and [R-Studio](https://www.r-studio.com/RAID_Recovery_Presentation.shtml). You do not need both immediately. Check the current edition limits and service-use licensing before purchasing or using a product commercially.

Develop the following skills through synthetic cases and documented images:

- Plan acquisition around errors, interruptions, available storage, and priority files.
- Understand the distinction between data read successfully, unattempted areas, and unreadable areas in an acquisition record.
- Compare alternative filesystem interpretations without writing changes to the preserved source.
- Recognise false positives from signature searches and distinguish duplicate results from additional recovered content.
- Learn RAID 0, RAID 1, and RAID 5 fundamentals, then practise virtual reconstruction from copies of member images.
- Understand disk order, stripe size, layout, offsets, and the role of filesystem validation in confirming a proposed RAID arrangement.
- Add LVM or a NAS layout only when basic RAID examples are clear.

R-Studio documents virtual reconstruction from drives or member images. Use disposable virtual members for learning; do not practise by rebuilding a live array containing valuable data. [Vendor RAID documentation](https://www.r-studio.com/RAID_Recovery_Presentation.shtml)

For advanced acquisition exercises, simulate faults through documented test methods rather than creating failing hardware. Preserve mapfiles and notes. Do not add an extra full read of a failing real drive just to calculate a source hash; image and file validation need to fit the device's condition.

Understand the limits of write protection. A hardware write blocker prevents host writes, but does not stop a drive's internal controller from modifying its own storage. [CGSecurity's write-blocker discussion](https://www.cgsecurity.org/testdisk_doc/forensics.html)

Your advanced capstone is a blind practice case: another person gives you a disposable image with a documented change you have not seen. Identify the problem, recover what is recoverable, verify the result against the hidden baseline afterward, and explain any errors in your initial hypothesis.

Move on when your decisions can be reviewed from the record, your proposed RAID layouts survive file validation, and you can recognise situations that need a physical-recovery specialist. Being advanced in logical recovery does not establish competence in mechanical repairs.

**Stage 5 — Specialisation: choose a main branch and obtain supervised practice.** For your original hard-drive interest, start with the HDD branch. You can learn relevant electronics alongside earlier logical work. You do not need to wait until every software exercise is finished before seeking a mentor.

| Branch | Topics to develop | Reading and learning environment |
|---|---|---|
| HDD electronics, firmware, and physical recovery | Device-level diagnosis, appropriate acquisition hardware, drive-specific calibration, donor compatibility, firmware-related faults, and mechanical failures | B6 first; selected B7 later; current model-specific training and supervised work in a suitable recovery lab |
| SSD and flash recovery | NAND architecture, controllers, logical-to-physical mapping, wear management, error correction, interfaces, and recovery limits | B8 selectively; current controller/device documentation; specialist training and supervised donor-media practice |
| RAID, NAS, and complex storage | Multiple-disk layouts, volume managers, storage metadata, incomplete acquisitions, and cross-checking reconstructed data | Selected B2/B4; current recovery-tool and storage-system documentation; a disposable multi-image lab |
| Digital investigations, optional | Interpreting acquired systems, activity records, and evidential findings | B9; documented forensic datasets; investigation-specific training |

For electronics, begin with low-voltage teaching circuits and scrap boards. Learn component identification, basic measurement, power behaviour, and soldering on practice material. Use an electronics mentor for bench technique and instrument safety. Choose tools with that mentor after you know what work you will perform.

For HDDs, treat donor selection, calibration data, firmware intervention, and internal mechanical work as model-specific learning. Reading a generic procedure is not enough to choose an intervention on a customer drive. Internal work needs the appropriate controlled clean-air environment and supervised technique. [Seagate's physical-recovery guidance](https://www.seagate.com/files/www-content/services-software/en-us/docs/data-loss-faq-tp-638-1-1206us.pdf)

For SSDs, study the relationship between TRIM and garbage collection. Their behaviour can change what data remains available; recoverability depends on the device and circumstances. [Kingston's SSD explanation](https://www.kingston.com/en/ssd/ssd-faq?linkId=89161486) Chip removal is not a universal route to usable files. Learn how controller mappings, data availability, and required encryption keys affect a case.

ACE Lab, the organisation in Prague discussed earlier, lists basic and expert training in several recovery areas, including online options. Its current course listings are a place to investigate specialist instruction, not evidence that a short course makes someone an expert. [ACE Lab training](https://www.acelab.eu.com/data-recovery-training.php?tid=21), [online course descriptions](https://www.acelab.eu.com/data-recovery-training/online-training.php)

Before paying for training, ask what prerequisites apply, which drive/controller families are covered, what hands-on access is included, whether equipment is provided, and what support follows the course. Ask for current fees, dates, and course language. Compare the syllabus with the gap you need to close.

Move toward independent work only within the scope you have demonstrated under supervision. Ask a qualified mentor to review your assessment, preservation choices, acquisition plan, validation, and reasons for stopping or referring a case.

**Stage 6 — Expert practice: become consistently reliable in your specialty.** There is no single additional textbook that creates this stage. You build a body of work that shows sound decisions across varied cases, including unsuccessful ones.

Your regular reading should include current product manuals, relevant device documentation, known limitations, support notes, and carefully chosen storage or filesystem research. Read these to answer case-specific questions. For example, a filesystem specification explains a structure; it does not necessarily describe every recovery application's handling of damaged versions of it.

Maintain a private technical knowledge base recording the device or image, observed symptoms, hypotheses, evidence, tool versions, intervention, outcome, and limitations. Keep successful and failed approaches separate. Do not generalise a procedure from one drive family to all drives.

Develop expertise in:

- Choosing a diagnosis and acquisition plan with limited evidence.
- Recognising when additional reads or interventions could worsen a case.
- Explaining uncertainty without promising recoverability.
- Validating recovered content and reporting partial results accurately.
- Protecting customer information and obtaining authorisation for the agreed work.
- Keeping traceable records that another specialist can review.
- Knowing which cases to refer to another specialty or a better-equipped lab.

Have a peer review selected case reports. Investigate disagreements between your conclusions and theirs. If you provide services, use a defined intake process, clear scope, suitable software licences, secure storage, and an agreed retention/deletion policy. Check applicable local requirements when you begin providing services; this plan does not establish them.

Evidence of expert practice is a sustained pattern of reliable work within a stated scope, not a specific case count or a certificate title. You should be able to explain both why an intervention was justified and why a different case should be left alone or referred.

**Stage 7 — Mastery: keep improving the work and help others do it well.** Mastery is continuing development within a specialty. Storage technologies and supported device families change, and some cases remain unrecoverable even for excellent labs.

Useful mastery projects include creating a well-documented synthetic test collection, improving a read-only filesystem inspection tool, publishing reproducible recovery-method comparisons using your own data, contributing a confirmed documentation correction, or teaching a supervised exercise with known expected results.

Evaluate improvements against a recorded baseline. Describe the failure conditions tested, what was actually recovered, and where the method did not work. Separate observations from assumptions. Seek review from experienced practitioners and revise your conclusions when the evidence changes.

Keep learning adjacent areas without assuming that depth in one transfers automatically to another. Maintain a list of cases and technologies you handle, those you handle only with help, and those you refer. Sound limits are part of strong professional judgment.

For encrypted media, learn normal use of available owner passwords and recovery keys. Missing required keys can limit recovery. Physically acquiring bytes does not guarantee access to usable files.

**The technical references to keep.** Open the relevant document when you need it; there is no benefit in reading every specification before the first practice case. Recheck for updates at the point of use.

| Reference | When to use it |
|---|---|
| [TestDisk and PhotoRec documentation](https://www.cgsecurity.org/testdisk_doc/) | Image-based recovery exercises, tool behaviour, and current usage instructions |
| [CGSecurity's ddrescue chapter](https://www.cgsecurity.org/testdisk_doc/ddrescue.html) | Imaging concepts, resume records, and planning a copy before filesystem work |
| [The Sleuth Kit](https://www.sleuthkit.org/sleuthkit/) | Inspecting volume and filesystem structures in images |
| [DMDE recovery manual](https://dmde.com/manual/datarecovery.html) and [failing-drive guidance](https://dmde.com/manual/badrecovery.html) | Application-specific recovery behaviour and recognising the need for specialist equipment |
| [R-Studio RAID documentation](https://www.r-studio.com/RAID_Recovery_Presentation.shtml) | Learning virtual reconstruction from member images |
| [Microsoft exFAT specification](https://learn.microsoft.com/en-us/windows/win32/fileio/exfat-specification) | exFAT structures and field meanings |
| [Linux ext4 documentation](https://docs.kernel.org/filesystems/ext4/index.html) | ext4 structures, allocation, and journaling |
| [Apple File System Reference](https://developer.apple.com/support/downloads/Apple-File-System-Reference.pdf) | APFS concepts when you choose that filesystem; check the document revision against the case |
| [NVM Express specifications](https://nvmexpress.org/specifications/) | Relevant SSD interface and status definitions at the specialist stage |
| [NIST CFReDS](https://www.nist.gov/programs-projects/computer-forensic-reference-data-sets) and [dataset portal](https://cfreds.nist.gov/all/) | Documented practice material and tool-validation exercises |

The GNU project also publishes a [ddrescue manual](https://www.gnu.org/software/ddrescue/manual/ddrescue_manual.html). That official site could not be opened during this research session, so the accessible CGSecurity chapter above is provided as a companion route. Consult the manual matching your installed version before using options.

**A practical first twelve weeks.** This is an example allocation for roughly six to ten hours a week. Repeat a block if the checkpoint is unclear. It is a foundation schedule, not a prediction that you will become a specialist in twelve weeks.

| Weeks | Reading and practice | Result to keep |
|---|---|---|
| 1–2 | B1 basics; Linux VM; disposable file operations; start the glossary | Shell notes and the known test-file collection |
| 3–4 | B2 storage chapters; sectors, offsets, partitions, filesystems; inspect file copies | A diagram explaining storage layers and a baseline manifest |
| 5–6 | Selected B3; image handling; baseline versus working copies; acquisition records | A reproducible image-handling exercise |
| 7–8 | Simple deletion and partition exercises; TestDisk/PhotoRec comparison | Two or three case reports with verified outcomes |
| 9–10 | B4 partition/FAT material; a read-only hex inspection; a small parser if ready | Evidence linking metadata to a recovered test file |
| 11–12 | Start NTFS material; try one documented external dataset; review gaps | A small portfolio, an honest progress review, and a plan for the next month |

From there, deepen NTFS and exFAT, expand the intermediate case collection, and seek supervised exposure. Hardware depth develops through substantial practice and mentoring; do not set a fixed date for becoming an expert. Reassess your pace using demonstrated skills rather than time elapsed.

**Equipment and spending.** Begin with the computer you already have, a Linux VM, free reading, and small disposable images. Add healthy storage when you need space for independent baselines, working copies, and output. Account for both capacity and backups.

For physical-device practice, use media you can afford to lose and identify the exact source, destination, interface, and power requirements before connecting it. Your original damaged disk is a separate recovery case. A drive showing errors, unusual noises, or unstable behaviour needs assessment before further reads; imaging is itself an operation on the device. [DMDE's failing-drive guidance](https://dmde.com/manual/badrecovery.html)

When a lab or mentor introduces hardware work, decide with them which measurement equipment, soldering setup, acquisition hardware, and controlled work environment are needed. There is no reason to buy a professional recovery platform before choosing a specialty and learning its requirements.

**Finding a lab or mentor from Bangladesh.** Start looking during early image-based practice rather than after the last book. Prepare a short introduction describing your CSE background, practice cases, current limits, and the skills you want to observe. Offer your documented synthetic case portfolio; avoid including other people's private data.

Look for a lab that can explain its recovery process and referral limits. Ask whether trainees can observe diagnosis, acquisition, validation, and reporting; whether destructive work is kept to donor practice media; who supervises physical interventions; and how customer information is handled. A general computer-repair shop may offer useful electronics experience while referring specialist recovery work elsewhere.

A remote mentor can review image-based cases and reasoning. Physical bench skills need an appropriate practical setting. If travel for specialist training becomes feasible, compare current prerequisites, hands-on access, total cost, and the equipment you will be able to use afterward. This roadmap does not assume that study abroad is necessary.

**What to keep in every practice case.** Use a new folder per case. Separate the original baseline from the intentionally changed working image. Keep recovered output and notes in their own locations. Hash healthy baseline images and known test files as appropriate; avoid adding reads to a failing real source solely for record-keeping.

```text
Case name:
Date:
Learning question:
Source type: synthetic image / documented dataset / supervised donor media
Permission or dataset conditions, if relevant:
Baseline location and known contents:
Baseline image/file hashes, where appropriate:
Working-copy location:
Intentional change or observed symptoms:
Tool names and versions:
Initial hypothesis and evidence:
Planned action and reason:
Conditions that would make me stop or refer:
Actions actually taken:
Recovered-output location:
Verification: hash match / open-and-check / parser check / unavailable baseline
Verified, partial, corrupt, missing, and duplicate results:
What remains uncertain:
What I learned:
Next question or exercise:
Mentor or peer feedback, if any:
```

For practice with a known baseline, hash comparisons give you a strong check of exact content. In a real case without originals, opening files and using format-aware checks supports validation but cannot prove every recovered byte is correct. State that limitation in the report.

**Your progress tracker.** Tick demonstrated outcomes, not simply completed reading. These are personal study checkpoints; readiness for customer work also needs an appropriate professional assessment of scope.

- [ ] I can explain the storage layers and the difference between recovery and reliable reuse.
- [ ] I can use Linux file operations without guessing about source and destination.
- [ ] I have a known test-file collection and a preserved baseline image.
- [ ] I can recover simple deleted-file and lost-partition examples from working copies.
- [ ] I can verify recovered test content and report damaged or missing results.
- [ ] I can explain important FAT and NTFS structures using my own image examples.
- [ ] I have several reproducible intermediate reports, including unsuccessful results.
- [ ] I can interpret acquisition records and explain relevant read-error limitations.
- [ ] I can reconstruct and verify a simple virtual RAID from disposable member images.
- [ ] I have selected a specialty and identified its current reading and training needs.
- [ ] I have supervised practical experience within that specialty.
- [ ] A qualified mentor or peer has reviewed my decisions and case records.
- [ ] I maintain a clear list of cases I handle, handle with help, or refer.
- [ ] I regularly update my knowledge and contribute reproducible learning material.

**If you forget this conversation.** Save this file and back it up somewhere you control. Record your current stage, last completed case, and next exercise at the end of each study session. You can continue directly from those notes, without needing this chat.

```text
Current stage:
Last case or exercise completed:
Book and section currently reading:
What I can demonstrate:
What still confuses me:
Next exercise:
Next review date, if I choose one:
```

If you later want help from a teacher, mentor, or assistant, share the roadmap and a short progress note such as:

> I am following this data-recovery roadmap. I have completed [exercises] and can demonstrate [skills]. I am currently studying [topic] and using [tools/versions]. Help me check my understanding and choose the next practice task. My valuable damaged drive remains a separate case.

**Start now with B1 and selected B2, while building the disposable practice environment.** Keep B3 and B4 as the next core reading, and choose the later references when your interests and experience identify a need.
