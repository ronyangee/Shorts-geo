import React from "react";
import { Composition } from "remotion";
import { EpisodeComposition } from "./Episode";
import { GermanyBrandsEp031, GERMANY_BRANDS_TOTAL_FRAMES } from "./GermanyBrandsEp031";
import { UsaBrandsEp032, USA_BRANDS_TOTAL_FRAMES } from "./UsaBrandsEp032";
import { KoreaBirthOddsEp033, KOREA_BIRTH_ODDS_TOTAL_FRAMES } from "./KoreaBirthOddsEp033";
import { JapanBrandsEp034, JAPAN_BRANDS_TOTAL_FRAMES } from "./JapanBrandsEp034";
import { JapanGridDivideEp035, JAPAN_GRID_TOTAL_FRAMES } from "./JapanGridDivideEp035";
import { EpisodeSchema, EpisodeData } from "./schemas/episode";
import showcase12sRaw from "../episodes/showcase-12s/episode.json";
import ep001Raw from "../episodes/ep-001/episode.json";
import ep002Raw from "../episodes/ep-002/episode.json";
import ep003Raw from "../episodes/ep-003/episode.json";
import ep004Raw from "../episodes/ep-004/episode.json";
import ep005Raw from "../episodes/ep-005/episode.json";
import ep006Raw from "../episodes/ep-006/episode.json";
import ep007Raw from "../episodes/ep-007/episode.json";
import ep008Raw from "../episodes/ep-008/episode.json";
import ep009Raw from "../episodes/ep-009/episode.json";
import ep010Raw from "../episodes/ep-010/episode.json";
import ep011Raw from "../episodes/ep-011/episode.json";
import ep012Raw from "../episodes/ep-012/episode.json";
import ep013Raw from "../episodes/ep-013/episode.json";
import ep014Raw from "../episodes/ep-014/episode.json";
import ep015Raw from "../episodes/ep-015/episode.json";
import ep016Raw from "../episodes/ep-016/episode.json";
import ep017Raw from "../episodes/ep-017/episode.json";
import ep018Raw from "../episodes/ep-018/episode.json";
import ep019Raw from "../episodes/ep-019/episode.json";
import ep020Raw from "../episodes/ep-020/episode.json";
import ep021Raw from "../episodes/ep-021/episode.json";
import ep022Raw from "../episodes/ep-022/episode.json";
import ep023Raw from "../episodes/ep-023/episode.json";
import ep024Raw from "../episodes/ep-024/episode.json";
import ep025Raw from "../episodes/ep-025/episode.json";
import ep026Raw from "../episodes/ep-026/episode.json";
import ep027Raw from "../episodes/ep-027/episode.json";
import ep028Raw from "../episodes/ep-028/episode.json";
import ep029Raw from "../episodes/ep-029/episode.json";
import ep030Raw from "../episodes/ep-030/episode.json";

const showcase12s = EpisodeSchema.parse(showcase12sRaw) as EpisodeData;
const ep001 = EpisodeSchema.parse(ep001Raw) as EpisodeData;
const ep002 = EpisodeSchema.parse(ep002Raw) as EpisodeData;
const ep003 = EpisodeSchema.parse(ep003Raw) as EpisodeData;
const ep004 = EpisodeSchema.parse(ep004Raw) as EpisodeData;
const ep005 = EpisodeSchema.parse(ep005Raw) as EpisodeData;
const ep006 = EpisodeSchema.parse(ep006Raw) as EpisodeData;
const ep007 = EpisodeSchema.parse(ep007Raw) as EpisodeData;
const ep008 = EpisodeSchema.parse(ep008Raw) as EpisodeData;
const ep009 = EpisodeSchema.parse(ep009Raw) as EpisodeData;
const ep010 = EpisodeSchema.parse(ep010Raw) as EpisodeData;
const ep011 = EpisodeSchema.parse(ep011Raw) as EpisodeData;
const ep012 = EpisodeSchema.parse(ep012Raw) as EpisodeData;
const ep013 = EpisodeSchema.parse(ep013Raw) as EpisodeData;
const ep014 = EpisodeSchema.parse(ep014Raw) as EpisodeData;
const ep015 = EpisodeSchema.parse(ep015Raw) as EpisodeData;
const ep016 = EpisodeSchema.parse(ep016Raw) as EpisodeData;
const ep017 = EpisodeSchema.parse(ep017Raw) as EpisodeData;
const ep018 = EpisodeSchema.parse(ep018Raw) as EpisodeData;
const ep019 = EpisodeSchema.parse(ep019Raw) as EpisodeData;
const ep020 = EpisodeSchema.parse(ep020Raw) as EpisodeData;
const ep021 = EpisodeSchema.parse(ep021Raw) as EpisodeData;
const ep022 = EpisodeSchema.parse(ep022Raw) as EpisodeData;
const ep023 = EpisodeSchema.parse(ep023Raw) as EpisodeData;
const ep024 = EpisodeSchema.parse(ep024Raw) as EpisodeData;
const ep025 = EpisodeSchema.parse(ep025Raw) as EpisodeData;
const ep026 = EpisodeSchema.parse(ep026Raw) as EpisodeData;
const ep027 = EpisodeSchema.parse(ep027Raw) as EpisodeData;
const ep028 = EpisodeSchema.parse(ep028Raw) as EpisodeData;
const ep029 = EpisodeSchema.parse(ep029Raw) as EpisodeData;
const ep030 = EpisodeSchema.parse(ep030Raw) as EpisodeData;

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="Showcase12s"
        component={EpisodeComposition}
        durationInFrames={showcase12s.durationFrames}
        fps={showcase12s.fps}
        width={showcase12s.width}
        height={showcase12s.height}
        defaultProps={{ episode: showcase12s }}
      />
      <Composition
        id="ChannelTunnelEp001"
        component={EpisodeComposition}
        durationInFrames={ep001.durationFrames}
        fps={ep001.fps}
        width={ep001.width}
        height={ep001.height}
        defaultProps={{ episode: ep001 }}
      />
      <Composition
        id="PanamaCanalEp002"
        component={EpisodeComposition}
        durationInFrames={ep002.durationFrames}
        fps={ep002.fps}
        width={ep002.width}
        height={ep002.height}
        defaultProps={{ episode: ep002 }}
      />
      <Composition
        id="DiomedeEp003"
        component={EpisodeComposition}
        durationInFrames={ep003.durationFrames}
        fps={ep003.fps}
        width={ep003.width}
        height={ep003.height}
        defaultProps={{ episode: ep003 }}
      />
      <Composition
        id="PheasantEp004"
        component={EpisodeComposition}
        durationInFrames={ep004.durationFrames}
        fps={ep004.fps}
        width={ep004.width}
        height={ep004.height}
        defaultProps={{ episode: ep004 }}
      />
      <Composition
        id="PointNemoEp005"
        component={EpisodeComposition}
        durationInFrames={ep005.durationFrames}
        fps={ep005.fps}
        width={ep005.width}
        height={ep005.height}
        defaultProps={{ episode: ep005 }}
      />
      <Composition
        id="SvalbardEp006"
        component={EpisodeComposition}
        durationInFrames={ep006.durationFrames}
        fps={ep006.fps}
        width={ep006.width}
        height={ep006.height}
        defaultProps={{ episode: ep006 }}
      />
      <Composition
        id="BirTawilEp007"
        component={EpisodeComposition}
        durationInFrames={ep007.durationFrames}
        fps={ep007.fps}
        width={ep007.width}
        height={ep007.height}
        defaultProps={{ episode: ep007 }}
      />
      <Composition
        id="BaarleEp008"
        component={EpisodeComposition}
        durationInFrames={ep008.durationFrames}
        fps={ep008.fps}
        width={ep008.width}
        height={ep008.height}
        defaultProps={{ episode: ep008 }}
      />
      <Composition
        id="RichatEp009"
        component={EpisodeComposition}
        durationInFrames={ep009.durationFrames}
        fps={ep009.fps}
        width={ep009.width}
        height={ep009.height}
        defaultProps={{ episode: ep009 }}
      />
      <Composition
        id="SocotraEp010"
        component={EpisodeComposition}
        durationInFrames={ep010.durationFrames}
        fps={ep010.fps}
        width={ep010.width}
        height={ep010.height}
        defaultProps={{ episode: ep010 }}
      />
      <Composition
        id="CatatumboEp011"
        component={EpisodeComposition}
        durationInFrames={ep011.durationFrames}
        fps={ep011.fps}
        width={ep011.width}
        height={ep011.height}
        defaultProps={{ episode: ep011 }}
      />
      <Composition
        id="DarvazaEp012"
        component={EpisodeComposition}
        durationInFrames={ep012.durationFrames}
        fps={ep012.fps}
        width={ep012.width}
        height={ep012.height}
        defaultProps={{ episode: ep012 }}
      />
      <Composition
        id="GibraltarEp013"
        component={EpisodeComposition}
        durationInFrames={ep013.durationFrames}
        fps={ep013.fps}
        width={ep013.width}
        height={ep013.height}
        defaultProps={{ episode: ep013 }}
      />
      <Composition
        id="OrkneyEp014"
        component={EpisodeComposition}
        durationInFrames={ep014.durationFrames}
        fps={ep014.fps}
        width={ep014.width}
        height={ep014.height}
        defaultProps={{ episode: ep014 }}
      />
      <Composition
        id="UyuniEp015"
        component={EpisodeComposition}
        durationInFrames={ep015.durationFrames}
        fps={ep015.fps}
        width={ep015.width}
        height={ep015.height}
        defaultProps={{ episode: ep015 }}
      />
      <Composition
        id="SilfraEp016"
        component={EpisodeComposition}
        durationInFrames={ep016.durationFrames}
        fps={ep016.fps}
        width={ep016.width}
        height={ep016.height}
        defaultProps={{ episode: ep016 }}
      />
      <Composition
        id="DeadSeaEp017"
        component={EpisodeComposition}
        durationInFrames={ep017.durationFrames}
        fps={ep017.fps}
        width={ep017.width}
        height={ep017.height}
        defaultProps={{ episode: ep017 }}
      />
      <Composition
        id="WhittierEp018"
        component={EpisodeComposition}
        durationInFrames={ep018.durationFrames}
        fps={ep018.fps}
        width={ep018.width}
        height={ep018.height}
        defaultProps={{ episode: ep018 }}
      />
      <Composition
        id="SetenilEp019"
        component={EpisodeComposition}
        durationInFrames={ep019.durationFrames}
        fps={ep019.fps}
        width={ep019.width}
        height={ep019.height}
        defaultProps={{ episode: ep019 }}
      />
      <Composition
        id="GuoliangEp020"
        component={EpisodeComposition}
        durationInFrames={ep020.durationFrames}
        fps={ep020.fps}
        width={ep020.width}
        height={ep020.height}
        defaultProps={{ episode: ep020 }}
      />
      <Composition
        id="IjenEp021"
        component={EpisodeComposition}
        durationInFrames={ep021.durationFrames}
        fps={ep021.fps}
        width={ep021.width}
        height={ep021.height}
        defaultProps={{ episode: ep021 }}
      />
      <Composition
        id="SandwichHarborEp022"
        component={EpisodeComposition}
        durationInFrames={ep022.durationFrames}
        fps={ep022.fps}
        width={ep022.width}
        height={ep022.height}
        defaultProps={{ episode: ep022 }}
      />
      <Composition
        id="UrosEp023"
        component={EpisodeComposition}
        durationInFrames={ep023.durationFrames}
        fps={ep023.fps}
        width={ep023.width}
        height={ep023.height}
        defaultProps={{ episode: ep023 }}
      />
      <Composition
        id="RetbaEp024"
        component={EpisodeComposition}
        durationInFrames={ep024.durationFrames}
        fps={ep024.fps}
        width={ep024.width}
        height={ep024.height}
        defaultProps={{ episode: ep024 }}
      />
      <Composition
        id="LencoisEp025"
        component={EpisodeComposition}
        durationInFrames={ep025.durationFrames}
        fps={ep025.fps}
        width={ep025.width}
        height={ep025.height}
        defaultProps={{ episode: ep025 }}
      />
      <Composition
        id="DallolEp026"
        component={EpisodeComposition}
        durationInFrames={ep026.durationFrames}
        fps={ep026.fps}
        width={ep026.width}
        height={ep026.height}
        defaultProps={{ episode: ep026 }}
      />
      <Composition
        id="RacetrackEp027"
        component={EpisodeComposition}
        durationInFrames={ep027.durationFrames}
        fps={ep027.fps}
        width={ep027.width}
        height={ep027.height}
        defaultProps={{ episode: ep027 }}
      />
      <Composition
        id="NatronEp028"
        component={EpisodeComposition}
        durationInFrames={ep028.durationFrames}
        fps={ep028.fps}
        width={ep028.width}
        height={ep028.height}
        defaultProps={{ episode: ep028 }}
      />
      <Composition
        id="CrookedEp029"
        component={EpisodeComposition}
        durationInFrames={ep029.durationFrames}
        fps={ep029.fps}
        width={ep029.width}
        height={ep029.height}
        defaultProps={{ episode: ep029 }}
      />
      <Composition
        id="ItalyRomaniaEp030"
        component={EpisodeComposition}
        durationInFrames={ep030.durationFrames}
        fps={ep030.fps}
        width={ep030.width}
        height={ep030.height}
        defaultProps={{ episode: ep030 }}
      />
      <Composition
        id="GermanyBrandsEp031"
        component={GermanyBrandsEp031}
        durationInFrames={GERMANY_BRANDS_TOTAL_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="UsaBrandsEp032"
        component={UsaBrandsEp032}
        durationInFrames={USA_BRANDS_TOTAL_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="KoreaBirthOddsEp033"
        component={KoreaBirthOddsEp033}
        durationInFrames={KOREA_BIRTH_ODDS_TOTAL_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="JapanBrandsEp034"
        component={JapanBrandsEp034}
        durationInFrames={JAPAN_BRANDS_TOTAL_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="JapanGridDivideEp035"
        component={JapanGridDivideEp035}
        durationInFrames={JAPAN_GRID_TOTAL_FRAMES}
        fps={30}
        width={1080}
        height={1920}
      />
    </>
  );
};
