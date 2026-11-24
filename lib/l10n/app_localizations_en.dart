// ignore: unused_import
import 'package:intl/intl.dart' as intl;
import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for English (`en`).
class AppLocalizationsEn extends AppLocalizations {
  AppLocalizationsEn([String locale = 'en']) : super(locale);

  @override
  String get appTitle => 'Talk Shuffle';

  @override
  String get settings => 'Settings';

  @override
  String get save => 'Save';

  @override
  String get backToSettings => 'Back to Settings';

  @override
  String get rollDice => 'Roll Dice';

  @override
  String get complete => 'Done';

  @override
  String get rollNow => 'Roll Now';

  @override
  String get playWithOthers => 'To Session';

  @override
  String get playWithDice => 'Play with Dice';

  @override
  String get playWithCards => 'Play with Cards';

  @override
  String alwaysOpenWithDice(String randomLabel) {
    return 'Next launch: same flow as “$randomLabel”';
  }

  @override
  String get alwaysOpenWithDiceHint =>
      'Skips this menu and opens theme setup—the same path as the purple button above.';

  @override
  String get alwaysOpenWithCards => 'Open with cards on startup';

  @override
  String get startupDefaultSection => 'On next launch';

  @override
  String get selectThemePrompt => 'Tap “Roll Dice” to\nselect a theme!';

  @override
  String get selectThemePromptCard => 'Tap the button below to draw a card';

  @override
  String get themeResultAnnouncement => 'This theme came up!';

  @override
  String faceLabel(int faceNumber) {
    return 'Face $faceNumber';
  }

  @override
  String get themeInputHint => 'Enter theme or drag';

  @override
  String get dropHere => 'Drop here';

  @override
  String get randomSet => 'Random Set';

  @override
  String get reset => 'Reset';

  @override
  String get vibrationEnabled => 'Enable vibration';

  @override
  String get timerSoundEnabled => 'Timer end sound';

  @override
  String get faceThemesList => 'Display per face';

  @override
  String get faceThemesListWithLongPress =>
      'Themes per face (long-press to type your own)';

  @override
  String get themeCandidates => 'Theme Candidates';

  @override
  String get dragAndDropHint => 'Drag & drop to the text boxes on the left';

  @override
  String get tutorialWelcome => 'Welcome to Talk Shuffle';

  @override
  String get tutorialWelcomeBody =>
      'Spark conversation at work or with your team. Dice and cards give you random prompts so talk flows naturally.';

  @override
  String get tutorialRollDice => 'Roll the Dice';

  @override
  String get tutorialRollDiceBody =>
      'Tap \"Roll Dice\" to roll the dice and pick a random theme.';

  @override
  String get tutorialOneOnOne => '1-on-1';

  @override
  String get tutorialOneOnOneBody =>
      'Move through phases from check-in to wrap-up, picking one prompt each step. Great for solo reflection or manager–report 1-on-1s.';

  @override
  String get tutorialWorkModes => 'Work conversations';

  @override
  String get tutorialWorkModesBody =>
      'Use 1-on-1, value cards, and group discussion for team or one-to-one dialogue. Open the lightbulb tip on each theme screen anytime for how-to details.';

  @override
  String get tutorialValues => 'Discover Your Values';

  @override
  String get tutorialValuesBody =>
      'With value cards, rank what matters to you and share with the group—great for building mutual understanding.';

  @override
  String get tutorialGroupDiscussion => 'Group Discussion';

  @override
  String get tutorialGroupDiscussionBody =>
      'Pick topics by category and discuss one theme together. Use the timer to keep the session on track.';

  @override
  String get tutorialPlayersHistory => 'Players & Session History';

  @override
  String get tutorialPlayersHistoryBody =>
      'Set player count, names, and timers before you start. After each session, results are saved so you can look back later.';

  @override
  String get tutorialReady => 'You\'re All Set';

  @override
  String get tutorialReadyBody =>
      'Pick a theme on the home screen and jump in. Pro Spark modes (Mashup and Conversation bingo) are there too. Reopen how-to tips anytime from the lightbulb on each theme screen.';

  @override
  String get skip => 'Skip';

  @override
  String get start => 'Start';

  @override
  String get showTutorial => 'Show Tutorial';

  @override
  String get themeCube => 'Themes';

  @override
  String get yourThemes => 'Choose topics to talk about';

  @override
  String get useVariantsToChooseTheme => 'Drag to the left';

  @override
  String get themeTapToReplaceHint =>
      'Tap a theme above, then tap a candidate below';

  @override
  String get themeSelectFaceFirst => 'Tap a theme above first';

  @override
  String get themeSurprised => 'Something surprising';

  @override
  String get themeFutureDream => 'Future dream';

  @override
  String get themeLoveStory => 'Love story';

  @override
  String get themeRecommendedBook => 'Recommended book';

  @override
  String get themeRecentHobby => 'Recent hobby';

  @override
  String get themeDislike => 'Something I dislike';

  @override
  String get themeFavoriteMovie => 'Favorite movie';

  @override
  String get themeTreasure => 'Something I treasure';

  @override
  String get themeCried => 'Something that made me cry';

  @override
  String get themeLaughed => 'Something that made me laugh';

  @override
  String get themeMoved => 'Something that moved me';

  @override
  String get themeRegret => 'Something I regret';

  @override
  String get themeProud => 'Something I\'m proud of';

  @override
  String get themeEmbarrassed => 'Something embarrassing';

  @override
  String get themeFavoriteMusic => 'Favorite music';

  @override
  String get themeFavoriteAnime => 'Favorite anime';

  @override
  String get themeFavoriteGame => 'Favorite game';

  @override
  String get themeFavoriteFood => 'Favorite food';

  @override
  String get themeWantToVisit => 'Place I want to visit';

  @override
  String get themeFavoriteSport => 'Favorite sport';

  @override
  String get themeFriendMemory => 'Memory with friends';

  @override
  String get themeFamilyMemory => 'Memory with family';

  @override
  String get themeGrateful => 'Something I\'m grateful for';

  @override
  String get themeSupporting => 'Someone I\'m supporting';

  @override
  String get themeWantToDo => 'Something I want to do';

  @override
  String get themeWantToAchieve => 'Something I want to achieve';

  @override
  String get themeDreamJob => 'Dream job';

  @override
  String get themeWantToVisitCountry => 'Country I want to visit';

  @override
  String get themeRecentEvent => 'Recent event';

  @override
  String get themeTodayEvent => 'Today\'s event';

  @override
  String get themeWeekendPlan => 'Weekend plan';

  @override
  String get themeRelaxMethod => 'How I relax';

  @override
  String get themeStressRelief => 'How I relieve stress';

  @override
  String get themeMorningRoutine => 'Morning routine';

  @override
  String get themeFavoriteWord => 'Favorite word';

  @override
  String get themeMotto => 'Motto';

  @override
  String get themeImportantThing => 'Important thing';

  @override
  String get themeBelief => 'Something I believe in';

  @override
  String get themeLifeLesson => 'Life lesson';

  @override
  String get themeRecentWorry => 'Recent worry';

  @override
  String get themeProudOf => 'Something I\'m proud of';

  @override
  String get themeUniqueSkill => 'Unique skill';

  @override
  String get themeSecret => 'Something I keep secret';

  @override
  String get themeChildhoodMemory => 'Childhood memory';

  @override
  String get sessionSetup => 'Session Setup';

  @override
  String get playModeLabel => 'Play mode';

  @override
  String get playModeDice => 'With dice';

  @override
  String get playModeTopicCard => 'With topic cards';

  @override
  String get drawTopic => 'Draw topic';

  @override
  String get phaseCheckIn => 'Before meeting';

  @override
  String get phaseCheckOut => 'After meeting';

  @override
  String get checkInPickOnePrompt => 'Choose one question from these';

  @override
  String get checkInHowManyPrompt => 'How many cards?';

  @override
  String get checkInCardsOne => '1 card';

  @override
  String get checkInCardsTwo => '2 cards';

  @override
  String get checkInCardsThree => '3 cards';

  @override
  String get checkInDrawCountButton => 'Draw this many';

  @override
  String get levelBeginner => 'Beginner';

  @override
  String get levelIntermediate => 'Intermediate';

  @override
  String get levelAdvanced => 'Advanced';

  @override
  String get reselectQuestion => 'Choose again';

  @override
  String get chosenCardLabelBefore => 'Question chosen (before meeting)';

  @override
  String get chosenCardLabelAfter => 'Question chosen (after meeting)';

  @override
  String get playerCount => 'Number of participants';

  @override
  String get timerSettings => 'Timer Settings';

  @override
  String get enableTimer => 'Enable Timer';

  @override
  String get enableVoting => 'Vote after session';

  @override
  String get sessionPreviewVoting => 'Voting after session';

  @override
  String get sessionPreviewNoVoting => 'No voting';

  @override
  String get timerDuration => 'Duration';

  @override
  String get timerTimeUp => 'Time\'s up';

  @override
  String get timerExtendOneMinute => '+1 min';

  @override
  String playerName(int number) {
    return 'Player $number';
  }

  @override
  String get startSession => 'Start Session';

  @override
  String currentPlayer(int current, int total) {
    return 'Player $current/$total\'s turn';
  }

  @override
  String get nextPlayer => 'Next Player';

  @override
  String get endSession => 'End Session';

  @override
  String get sessionSummary => 'Session Summary';

  @override
  String get sessionCompleteMessage => 'Everyone has had their turn.';

  @override
  String get sessionCompleteAcknowledgeMessage =>
      'The session has ended. Your session has been saved to history.';

  @override
  String get sessionCompleteEndButton => 'End';

  @override
  String get sessionCompleteAcknowledgeButton => 'Close';

  @override
  String round(int number) {
    return 'Round $number';
  }

  @override
  String get pause => 'Pause';

  @override
  String get resume => 'Resume';

  @override
  String get share => 'Share';

  @override
  String get newSession => 'New Session';

  @override
  String get sessionSummaryScreenTitle => 'Summary of the session you just had';

  @override
  String get voteTitle => 'Who was the most fun?';

  @override
  String get voteSubtitle => 'Cast one vote for the most fun story this round.';

  @override
  String voteVoterLabel(String player) {
    return 'Voter: $player';
  }

  @override
  String get voteResultsTitle => 'Voting results';

  @override
  String voteCount(int count) {
    return '$count votes';
  }

  @override
  String get voteSkip => 'Skip voting';

  @override
  String get sessionEndButton => 'End session';

  @override
  String sessionSummaryPlayerTheme(String player) {
    return '$player\'s topic';
  }

  @override
  String get historyTitle => 'History';

  @override
  String get aboutApp => 'About App';

  @override
  String get support => 'Support';

  @override
  String get rateApp => 'Rate this app';

  @override
  String get privacyPolicy => 'Privacy Policy';

  @override
  String get proPaywallTitle => 'Talk Shuffle Pro';

  @override
  String get proPaywallSubtitle =>
      'Unlock Spark modes, save presets, and share session history.';

  @override
  String get proBenefitSparkModes =>
      'Spark modes (Mashup & Conversation bingo)';

  @override
  String get proBenefitExport => 'Share session history as text';

  @override
  String get proBenefitPreset => 'Save named presets (up to 10)';

  @override
  String get proBadge => 'Pro';

  @override
  String get homeSparkModesLabel => 'Spark modes';

  @override
  String get proUnlock => 'Buy Pro';

  @override
  String proUnlockWithPrice(String price) {
    return 'Buy Pro — $price';
  }

  @override
  String get proUnlockDebug => 'debug: turn Pro on';

  @override
  String get proRestore => 'Already purchased?';

  @override
  String get proDebugHint =>
      'Debug build — both buttons turn Pro on locally (store not connected).';

  @override
  String get proPurchaseUnavailable =>
      'Purchases are not available on this device';

  @override
  String get proPurchaseCanceled => 'Purchase canceled';

  @override
  String get proPurchasePending => 'Purchase is pending approval';

  @override
  String get proPurchaseError => 'Purchase failed. Please try again.';

  @override
  String get proRestoreNothing => 'No Pro purchase found';

  @override
  String get proRestoreSuccess => 'Pro restored';

  @override
  String get proDebugSectionTitle => 'Pro (debug)';

  @override
  String get proDebugSectionSubtitle =>
      'Toggle ON/OFF to retest. Hidden in release builds.';

  @override
  String get proDebugGatingToggle => 'Try Pro gating';

  @override
  String get proDebugGatingSubtitle =>
      'When OFF, share and preset save always work';

  @override
  String get proDebugProToggle => 'Pro on';

  @override
  String get proDebugProSubtitle => 'Turn OFF to show the paywall again';

  @override
  String get proDebugShowPaywall => 'Show paywall';

  @override
  String get proDebugShowPaywallSubtitle => 'Turns Pro off and opens the sheet';

  @override
  String get historyEmptyMessage => 'No records yet';

  @override
  String get historyEmptyFiltered => 'No records for this filter';

  @override
  String historyListItemTitle(String date, String mode) {
    return 'Played $mode on $date';
  }

  @override
  String historyPlayerCount(int count) {
    return '$count players';
  }

  @override
  String get historyPlayersTitle => 'Participants';

  @override
  String get historyDetailTitle => 'History Details';

  @override
  String get historySummaryTitle => 'Summary';

  @override
  String get historyTopicsTitle => 'Topics';

  @override
  String get historySelectedCardsTitle => 'Selected cards';

  @override
  String get historyDiscussionPromptsTitle => 'Prompts by player';

  @override
  String get historyDiscussionPromptsFootnote =>
      'Order is the order each prompt was shown. Each time you used “Another prompt,” a new line is added.';

  @override
  String get historyModeDice => 'Random';

  @override
  String get historyModeValueCards => 'Values';

  @override
  String get historyFilterAll => 'All';

  @override
  String get historyFilterDice => 'Random';

  @override
  String get historyFilterValueCards => 'Values';

  @override
  String get historyModeDiscussion => 'Group';

  @override
  String get historyFilterDiscussion => 'Group';

  @override
  String get historyModeOneOnOne => '1-on-1';

  @override
  String get historyFilterOneOnOne => '1-on-1';

  @override
  String get historyOneOnOnePromptsTitle => 'Prompts discussed';

  @override
  String historyOneOnOneSubtitle(int count) {
    return '$count phases';
  }

  @override
  String get historyDeleteAll => 'Delete all history';

  @override
  String get historyDeleteAllTitle => 'Delete all history?';

  @override
  String get historyDeleteAllMessage =>
      'All history on this device will be deleted.';

  @override
  String get historyDeleteOne => 'Delete this history';

  @override
  String get historyDeleteOneTitle => 'Delete this history?';

  @override
  String get historyDeleteOneMessage => 'This history cannot be restored.';

  @override
  String get historyShare => 'Share';

  @override
  String get historySaveAsPreset => 'Save settings as preset';

  @override
  String get historySaveAsPresetHint =>
      'Start the same setup in one tap next time (Pro)';

  @override
  String get historySaveAsPresetDialogTitle => 'Preset name';

  @override
  String get historySaveAsPresetUnavailable =>
      'This record can\'t be saved as a preset';

  @override
  String get historyShareHeader => 'Talk Shuffle — Session Record';

  @override
  String get historyShareFooter => 'Exported from Talk Shuffle';

  @override
  String historyShareSubject(String date, String mode) {
    return '$date $mode';
  }

  @override
  String get delete => 'Delete';

  @override
  String get cancel => 'Cancel';

  @override
  String get goToSessionSetup => 'Go to Session Setup';

  @override
  String get backToThemeSettings => 'Back to Theme Settings';

  @override
  String get timer30Seconds => '30 seconds';

  @override
  String get timer1Minute => '1 minute';

  @override
  String get timer2Minutes => '2 minutes';

  @override
  String get timer3Minutes => '3 minutes';

  @override
  String get timer5Minutes => '5 minutes';

  @override
  String get timerUnlimited => 'Unlimited';

  @override
  String get playerNamesOptional => 'Player Names (Optional)';

  @override
  String get playerNamesHint =>
      'You can specify player names. Tap the box below.';

  @override
  String get sessionPreviewTitle => 'This session';

  @override
  String sessionPreviewPlayers(int count) {
    return 'Play with $count players';
  }

  @override
  String sessionPreviewTimer(String timer) {
    return 'Time limit: $timer';
  }

  @override
  String get sessionPreviewNoTimer => 'No timer';

  @override
  String get modeSelectionTitle =>
      'Welcome to Talk Shuffle!\nChoose how to play';

  @override
  String get homeSectionEveryone =>
      'Roll the dice and get excited with random topics';

  @override
  String get homeSectionWork =>
      'Choose cards and share your values with each other';

  @override
  String get homeDiceLabel => 'Random topics';

  @override
  String get homeThemePickTitle => 'Choose a theme';

  @override
  String get homeRandomDecideLabel => 'Decide randomly';

  @override
  String get homeThemeShortGroupDiscussion => 'Group discussion';

  @override
  String get homeThemeShortValues => 'Discover Your Values';

  @override
  String get homeCardLabel => 'Theme selector';

  @override
  String get homeThemeTitleLine1 => 'Choose a';

  @override
  String get homeThemeTitleAccent => 'theme';

  @override
  String get homeThemeDescValues => 'Life, priorities, and what you believe';

  @override
  String get homeThemeDescGroupDiscussion => 'Topics to dig into as a team';

  @override
  String get backToModeSelection => 'Choose mode again';

  @override
  String get cardSettingsTitle => 'Choose Cards';

  @override
  String get selectDeckPrompt => 'Select a deck';

  @override
  String get playWithDeck => 'Play with this deck';

  @override
  String get deckTeamBuilding => 'Value cards';

  @override
  String get deckTeamBuildingDesc =>
      'Share values and deepen team understanding';

  @override
  String get deckGroupDiscussion => 'Group discussion';

  @override
  String get deckGroupDiscussionDesc =>
      'Team prompts on logic, creativity, estimation, ethics, geopolitics, AI, climate, democracy, demographics, migration, work, and communities';

  @override
  String get discussionScreenTitle => 'Discussion';

  @override
  String get discussionHint =>
      'Tap a face-down card to select it for discussion (tap again to deselect). The green number shows pick order. Scroll sideways to browse candidates.';

  @override
  String discussionPickTopicsInstruction(int n) {
    return 'Choose $n prompt(s) you will discuss this session.';
  }

  @override
  String discussionSelectionProgress(int selected, int target) {
    return '$selected / $target selected';
  }

  @override
  String discussionSnackbarSelectionCap(int n) {
    return 'You already selected the maximum ($n) for this session.';
  }

  @override
  String discussionSnackbarNeedMoreSelections(int n) {
    return 'Select $n more prompt(s) before continuing.';
  }

  @override
  String get discussionNextRoundButton => 'Next prompt';

  @override
  String discussionRoundProgress(int current, int total) {
    return 'Prompt $current of $total';
  }

  @override
  String get discussionPickTopicsAllOrSelectHint =>
      'Tip: you can also continue without selecting — all prompts on the table will be used in order.';

  @override
  String get discussionProceedToDiscussionButton => 'Continue to discussion';

  @override
  String discussionPerCategoryOption(int n) {
    return '$n per category';
  }

  @override
  String discussionPreviewPerCategory(int perCat, int total) {
    return 'Up to $perCat per category · pool up to $total';
  }

  @override
  String get discussionPreviewNeedCategorySelection =>
      'Select at least one category to see how many cards will appear.';

  @override
  String get discussionSelectAtLeastOneCategory =>
      'Select at least one category to start.';

  @override
  String discussionTableSummary(int perCat, int total) {
    return 'Up to $perCat per category · $total cards on the table';
  }

  @override
  String discussionTotalCardsOnTable(int n) {
    return '$n prompt(s) on the table';
  }

  @override
  String get discussionNextTopic => 'Another prompt';

  @override
  String get discussionNextTopicHelp =>
      'Optional: switch when you want a new angle';

  @override
  String discussionPromptQueue(int current, int total) {
    return 'Prompt queue · $current/$total · skip anytime';
  }

  @override
  String get discussionDeckScopeTitle => 'Max prompts per category';

  @override
  String get discussionDeckScopeHint =>
      'From each enabled category, take up to this many prompts for the table pool (less if the category runs out).';

  @override
  String get discussionThemeFilterTitle => 'Filter topics';

  @override
  String get discussionThemeFilterHint =>
      'Turn on the categories you want on the table (at least one).';

  @override
  String get discussionThemeFilterSelectAll => 'All';

  @override
  String get discussionThemeFilterClearAll => 'Clear';

  @override
  String get discussionTotalThemesOnTableTitle => 'Topics on the table';

  @override
  String get discussionTotalThemesOnTableHint =>
      'This session you will discuss exactly this many prompts. On the next screen, pick that many cards from the table (or leave none selected if you chose “All” and want every card in order).';

  @override
  String get discussionTotalThemesOnTableDropdownDisabled =>
      '(Select categories above first)';

  @override
  String discussionTotalThemesOnTableAllOption(int max) {
    return 'All ($max max)';
  }

  @override
  String discussionTotalThemesOnTableCountOption(int n) {
    return '$n prompts';
  }

  @override
  String discussionTotalThemesOnTableEffective(int count) {
    return 'This session: $count prompt(s) to discuss';
  }

  @override
  String get discussionDeckScopeFull => 'Full deck (shuffled)';

  @override
  String get discussionDeckScopeTen => '10 cards (random)';

  @override
  String get discussionDeckScopeSix => '6 cards (random)';

  @override
  String get discussionDeckScopeThree => '3 cards — deep dive';

  @override
  String discussionPreviewAllPrompts(int deck) {
    return 'Prompts: all $deck cards (shuffled)';
  }

  @override
  String discussionPreviewSampledPrompts(int n, int deck) {
    return 'Prompts: $n of $deck cards, picked at random';
  }

  @override
  String get discussionPreviewSessionEnd => 'Ends when you tap End discussion';

  @override
  String get discussionGroupKickoffTitle => 'Let\'s start the group discussion';

  @override
  String discussionGroupKickoffLead(int count) {
    return 'Discuss $count prompts together as a group.';
  }

  @override
  String get discussionGroupTopicsTitle => 'Today\'s prompts';

  @override
  String discussionGroupTopicsCount(int count) {
    return '$count prompts';
  }

  @override
  String get discussionGroupHint =>
      'Take turns or jump in freely — discuss as a group however you like.';

  @override
  String get discussionGroupTopicsEmpty =>
      'No prompts available. Try adjusting the topic filters.';

  @override
  String get discussionGroupReshuffle => 'Reshuffle prompts';

  @override
  String promptBelongsToTurn(String turnLabel) {
    return 'Speaking to this prompt: $turnLabel.';
  }

  @override
  String get discussionSessionPromptsTitle =>
      'Prompts by player (this session)';

  @override
  String get discussionPromptTimelineTitle => 'Prompt log (chronological)';

  @override
  String get discussionPromptTimelineSubtitle =>
      'Every confirmed prompt is logged here.';

  @override
  String get discussionTurnNotYet => '(Up next)';

  @override
  String get discussionWaitingPick => 'Tap a card to choose your prompt.';

  @override
  String get discussionPickFromCardsHeading =>
      'Face-down cards (scroll sideways)';

  @override
  String get discussionKickoffTitle => 'Everyone has a prompt';

  @override
  String discussionKickoffSpeakingLead(String order, String first) {
    return 'Suggested order: $order. Start with $first, then go one at a time so each prompt is heard before opening the floor.';
  }

  @override
  String discussionKickoffTimerNote(String buttonLabel, String duration) {
    return 'The group timer starts only after you tap \"$buttonLabel\" below. It counts down from $duration.';
  }

  @override
  String get discussionKickoffStartButton => 'Start discussion';

  @override
  String get discussionActiveFirstSpeakerCaption =>
      'Who speaks first (suggested)';

  @override
  String discussionActiveOrderLine(String order) {
    return 'Then continue in order: $order';
  }

  @override
  String get discussionFirstSpeakerTag => 'Starts';

  @override
  String get discussionDiscussionCardWithTimer =>
      'Use the timer as a soft guide. Use the prompts on the table as anchors and keep digging in together.';

  @override
  String get discussionDiscussionCardNoTimer =>
      'Use the prompts on the table as anchors and keep the conversation going together.';

  @override
  String get discussionEndDiscussionButton => 'End discussion';

  @override
  String get discussionConfirmTopic => 'Use this prompt';

  @override
  String get discussionLockedPick =>
      'Prompt locked — tap Next player when ready';

  @override
  String get discussionUncategorizedTitle => 'Prompts';

  @override
  String get discussionCatProbLogical => 'Logical structuring';

  @override
  String get discussionCatProbCreative => 'Creative thinking';

  @override
  String get discussionCatProbFermi => 'Fermi estimation';

  @override
  String get discussionCatProbDilemma => 'Ethical dilemmas';

  @override
  String get discussionCatSocGeo => 'Geography & geopolitics';

  @override
  String get discussionCatSocAiGap => 'AI & the digital divide';

  @override
  String get discussionCatSocClimate => 'Climate & environment';

  @override
  String get discussionCatSocDemocracy => 'Democracy & governance';

  @override
  String get discussionCatSocJapanDecline => 'Demographics & birth rates';

  @override
  String get discussionCatSocJapanImmigration => 'Migration & plural societies';

  @override
  String get discussionCatSocJapanWork => 'Work, pay & organizations';

  @override
  String get discussionCatSocJapanLocal => 'Rural areas & community services';

  @override
  String get deckCheckIn => 'Check-in & Check-out';

  @override
  String get deckCheckInDesc =>
      'For meeting start and end. Everyone shares briefly based on a question';

  @override
  String get deckSelfReflection => 'Self-reflection & 1-on-1';

  @override
  String get deckSelfReflectionDesc =>
      'Five layers from check-in through closing. For reflection or regular 1-on-1s';

  @override
  String get oneOnOnePhaseCheckin => 'Check-in';

  @override
  String get oneOnOnePhaseWorkStatus => 'Work & progress';

  @override
  String get oneOnOnePhaseWorkAndWorkstyle => 'Work & ways';

  @override
  String get oneOnOnePhaseSelfReflection => 'Growth';

  @override
  String get oneOnOnePhaseGrowthAndCareer => 'Growth & career';

  @override
  String get oneOnOnePhaseGrowth => 'Relations & FB';

  @override
  String get oneOnOnePhaseCareer => 'Career';

  @override
  String get oneOnOnePhaseMotivation => 'Work style';

  @override
  String get oneOnOnePhaseClosing => 'Closing';

  @override
  String oneOnOnePhaseProgress(int current, int total) {
    return 'Phase $current of $total';
  }

  @override
  String get oneOnOnePhaseHintCheckin =>
      'Mood and what you want to discuss today';

  @override
  String get oneOnOnePhaseHintWorkStatus =>
      'This week\'s work, progress, and blockers';

  @override
  String get oneOnOnePhaseHintWorkAndWorkstyle =>
      'Progress, blockers, motivation, and workload';

  @override
  String get oneOnOnePhaseHintSelfReflection =>
      'Learning, strengths, and meaning';

  @override
  String get oneOnOnePhaseHintGrowthAndCareer =>
      'Learning, strengths, and future direction';

  @override
  String get oneOnOnePhaseHintGrowth => 'Feedback and team relationships';

  @override
  String get oneOnOnePhaseHintCareer => 'Future direction and career questions';

  @override
  String get oneOnOnePhaseHintMotivation =>
      'Motivation and how you want to work';

  @override
  String get oneOnOnePhaseHintClosing =>
      'Commitments and carry-over to next time';

  @override
  String get oneOnOneFormatTitle => 'Today\'s 1-on-1 format';

  @override
  String get oneOnOneFormatSubtitle =>
      'Check-in and closing are always included.';

  @override
  String get oneOnOneFormatLite => 'Lite';

  @override
  String get oneOnOneFormatLiteDesc => 'Check-in → Work → Closing (3 phases)';

  @override
  String get oneOnOneFormatGrowth => 'Growth deep dive';

  @override
  String get oneOnOneFormatGrowthDesc => 'Lite + Growth & career (4 phases)';

  @override
  String get oneOnOneFormatRelationship => 'Relationship & feedback';

  @override
  String get oneOnOneFormatRelationshipDesc => 'Lite + Relationship (4 phases)';

  @override
  String get oneOnOneFormatFull => 'Full';

  @override
  String get oneOnOneFormatFullDesc => 'All 5 phases';

  @override
  String get oneOnOneStartSession => 'Start with this format';

  @override
  String get oneOnOnePickPrompt => 'Choose one prompt for this phase';

  @override
  String get oneOnOneMoreCandidates => 'Show other prompts';

  @override
  String get oneOnOneChangeQuestion => 'Choose a different prompt';

  @override
  String get oneOnOneTalkingAbout => 'Talk about this';

  @override
  String get oneOnOneAnotherQuestion => 'Another question (this phase)';

  @override
  String get oneOnOneNextPhase => 'Next phase';

  @override
  String get oneOnOnePreviousPhase => 'Previous phase';

  @override
  String get oneOnOneReviewThemes => 'Review today\'s themes';

  @override
  String get oneOnOneReviewStepLabel => 'Today\'s wrap-up';

  @override
  String get oneOnOneReviewThemesHint =>
      'Look back at the themes you chose, then wrap up.';

  @override
  String get oneOnOneBackToLastPhase => 'Back to closing';

  @override
  String get oneOnOneCompleteSession => 'End 1-on-1';

  @override
  String get oneOnOneThemeAgendaTitle => 'Today\'s themes';

  @override
  String oneOnOneThemeAgendaCount(int selected, int total) {
    return '$selected / $total';
  }

  @override
  String get oneOnOneThemeAgendaPending => 'Not selected';

  @override
  String get oneOnOneThemeAgendaSelecting => 'Choosing in this phase';

  @override
  String get oneOnOneSessionCompleteTitle => 'Nice work';

  @override
  String oneOnOneSessionCompleteMessage(int count) {
    return 'You covered $count themes today. Next time, start with check-in again.';
  }

  @override
  String get homeThemeShortOneOnOne => '1-on-1';

  @override
  String get homeThemeDescOneOnOne => 'Pick today\'s format and go';

  @override
  String get homeThemeShortMashup => 'Mashup';

  @override
  String get homeThemeDescMashup => 'Topic x angle, never the same twice';

  @override
  String get mashupTitle => 'Mashup';

  @override
  String get mashupAxesLabel => 'Reels in play';

  @override
  String get mashupSpin => 'Spin all';

  @override
  String get mashupSpinAgain => 'Spin again';

  @override
  String get mashupSpinHint => 'Spin to build a prompt';

  @override
  String get mashupLockAxis => 'Lock this reel';

  @override
  String get mashupUnlockAxis => 'Unlock this reel';

  @override
  String get historyModeMashup => 'Mashup';

  @override
  String get historyFilterMashup => 'Mashup';

  @override
  String get historyMashupPromptsTitle => 'Prompts discussed';

  @override
  String get mashupAllAxesLocked => 'Unlock at least one reel before spinning';

  @override
  String get mashupAxesRequired => 'Turn on at least one reel to start';

  @override
  String get mashupPresetLaunchError =>
      'This preset\'s reel settings are invalid. Start again from setup.';

  @override
  String get presetLaunchError =>
      'Couldn\'t start this preset. Check its settings and try again.';

  @override
  String get couldNotOpenLink => 'Couldn\'t open the link';

  @override
  String get mashupLeaveTitle => 'Leave this session?';

  @override
  String get mashupLeaveMessage => 'Your progress will not be saved.';

  @override
  String get mashupLeaveConfirm => 'Leave';

  @override
  String get mashupEmptySessionTitle => 'No prompts yet';

  @override
  String get mashupEmptySessionMessage =>
      'You have not spun any prompts yet. End anyway?';

  @override
  String get tutorialMashup => 'Mashup';

  @override
  String get tutorialMashupBody =>
      'Combine topic, angle, and twist into a fresh prompt (Pro Spark modes). Lock a reel to re-spin only part of it.';

  @override
  String get presetModeMashup => 'Mashup';

  @override
  String get presetModeSectionMashup => 'Mashup';

  @override
  String get presetSaveDialogHintMashup => 'e.g. Casual trio with twist';

  @override
  String presetSummaryMashupAxes(int count) {
    return '$count reels';
  }

  @override
  String get homeThemeShortBingo => 'Bingo';

  @override
  String get homeThemeDescBingo => 'Up to 6 players, board scales';

  @override
  String get bingoTitle => 'Conversation bingo';

  @override
  String get bingoSetupHint =>
      'We\'ll deal a 3×3 or 5×5 prompt board (max 6 players). Claim squares, score points, and complete a line for bingo.';

  @override
  String bingoBoardSizeHint(int rows, int cols) {
    return 'Board: $rows×$cols (scales with player count)';
  }

  @override
  String get bingoWinModeLabel => 'Win condition';

  @override
  String get bingoWinModeLine => 'Bingo on a line';

  @override
  String get bingoWinModeBlackout => 'Fill the board';

  @override
  String get bingoPickHint => 'Pick a square to talk about';

  @override
  String get bingoMarkCell => 'Marked it';

  @override
  String get bingoHotHint => 'One more square for bingo!';

  @override
  String get bingoFreeCenterLabel => 'FREE center';

  @override
  String get bingoFreeCenterHint =>
      'Classic rule: the center square starts marked';

  @override
  String get bingoFreeCenterBadge => 'FREE';

  @override
  String get bingoAdjacentOnlyLabel => 'Adjacent picks only';

  @override
  String get bingoAdjacentOnlyHint =>
      'You can only pick squares next to a marked one';

  @override
  String get bingoAdjacentBlocked => 'Pick a square next to a marked one';

  @override
  String get bingoFlipModeLabel => 'Flip mode';

  @override
  String get bingoFlipModeHint =>
      'Topics stay hidden until you tap to flip a square';

  @override
  String get bingoFlipPickHint => 'Tap a square to flip it';

  @override
  String get bingoFlipHiddenBadge => '?';

  @override
  String get bingoFlipAdjacentOnlyLabel => 'Adjacent flips only';

  @override
  String get bingoFlipAdjacentOnlyHint =>
      'You can only flip squares next to a marked one';

  @override
  String get bingoJam => 'Block';

  @override
  String get bingoJamThisCell => 'Block this square (once)';

  @override
  String get bingoJamNeedSelect => 'Pick a square first, then block';

  @override
  String get bingoJamDone => 'Blocked until the next player finishes';

  @override
  String get bingoJammedCell => 'That square is blocked';

  @override
  String get bingoExtraTurn => 'Bonus! Extra turn';

  @override
  String bingoPointsGained(int count) {
    return '+$count pts';
  }

  @override
  String get bingoBonusCellHint =>
      'Bonus square: extra points and an extra turn';

  @override
  String get bingoScoreTitle => 'Score';

  @override
  String bingoScorePoints(int count) {
    return '$count pts';
  }

  @override
  String bingoWinner(String name) {
    return '$name wins!';
  }

  @override
  String get bingoTie => 'It\'s a tie';

  @override
  String get bingoBingoTitle => 'Bingo!';

  @override
  String get bingoBingoMessageLine => 'You completed a line. Keep going?';

  @override
  String get bingoBingoMessageBlackout => 'The board is full.';

  @override
  String get bingoContinue => 'Keep going';

  @override
  String get historyModeBingo => 'Bingo';

  @override
  String get historyFilterBingo => 'Bingo';

  @override
  String get historyBingoPromptsTitle => 'Prompts discussed';

  @override
  String get bingoLeaveTitle => 'Leave this session?';

  @override
  String get bingoLeaveMessage => 'Your progress will not be saved.';

  @override
  String get bingoLeaveConfirm => 'Leave';

  @override
  String get bingoEmptySessionTitle => 'No prompts yet';

  @override
  String get bingoEmptySessionMessage =>
      'You have not marked any squares yet. End anyway?';

  @override
  String get tutorialBingo => 'Conversation bingo';

  @override
  String get tutorialBingoBody =>
      'Up to 6 players. Boards are 3×3 for 2–3 people and 5×5 for 4–6 (Pro Spark modes). Open Hints from the top-right for the full how-to.';

  @override
  String get bingoTipsTitle => 'Conversation bingo hints';

  @override
  String get bingoTipBasicTitle => 'Pick a square and talk';

  @override
  String get bingoTipBasicBody =>
      'Choose a square, talk it through, then tap Marked it. Turns rotate, and claimed squares get your color and number. Marked squares can\'t be taken again. Max 6 players.';

  @override
  String get bingoTipBoardTitle => 'FREE and hot squares';

  @override
  String get bingoTipBoardBody =>
      '2–3 players get a 3×3 board; 4–6 get 5×5. With FREE center on, the middle starts marked. Orange hot squares are one mark away from completing a line.';

  @override
  String get bingoTipScoreTitle => 'How scoring works';

  @override
  String get bingoTipScoreBody =>
      'Marking a square is +1, completing a line is +3. A gift bonus square is +2 plus an extra turn. Adjacent to your own square is +1; a consecutive turn adds +2.';

  @override
  String get bingoTipRulesTitle => 'Adjacent picks and blocks';

  @override
  String get bingoTipRulesBody =>
      'Adjacent only means you can only pick next to a marked square — sometimes a tougher prompt. Block locks the selected square until the next player finishes (once each).';

  @override
  String get bingoTipEndTitle => 'Bingo and ending';

  @override
  String get bingoTipEndBody =>
      'By default, a completed line is bingo. Keep going or end the session. You can also switch to fill-the-board mode.';

  @override
  String get modeTipsOpen => 'Hints';

  @override
  String get diceTipsTitle => 'Dice tips';

  @override
  String get diceTipRollTitle => 'Roll for a theme';

  @override
  String get diceTipRollBody =>
      'Tap Roll Dice to spin. When it stops, talk about the theme on that face, then pass to the next person.';

  @override
  String get diceTipSessionTitle => 'Players, timer, voting';

  @override
  String get diceTipSessionBody =>
      'Before you start, set player count, names, a timer, and optional end-of-session voting to match the room.';

  @override
  String get diceTipHistoryTitle => 'Saved in history';

  @override
  String get diceTipHistoryBody =>
      'When a session ends, it is saved. Open History from home to look back later.';

  @override
  String get valuesTipsTitle => 'Value card tips';

  @override
  String get discussionTipsTitle => 'Group discussion tips';

  @override
  String get discussionTipSetupTitle => 'Choose categories';

  @override
  String get discussionTipSetupBody =>
      'On setup, pick the deck, categories, and how many prompts land on the table. Leave filters open to keep the full pool.';

  @override
  String get discussionTipPickTitle => 'Pick what to discuss';

  @override
  String get discussionTipPickBody =>
      'After you start, choose prompts from the candidates. Discuss them in turn until everyone has spoken once.';

  @override
  String get discussionTipFlowTitle => 'Use the timer';

  @override
  String get discussionTipFlowBody =>
      'With the timer on, you get a per-person pace. Pause or extend when the conversation needs it.';

  @override
  String get oneOnOneTipsTitle => '1-on-1 tips';

  @override
  String get oneOnOneTipFormatTitle => 'Pick a format';

  @override
  String get oneOnOneTipFormatBody =>
      'Choose Lite through Full based on how deep you want to go. Check-in and wrap-up are always included.';

  @override
  String get oneOnOneTipPhaseTitle => 'One prompt per phase';

  @override
  String get oneOnOneTipPhaseBody =>
      'In each phase, pick one prompt, talk it through, then move on. You can swap candidates before advancing.';

  @override
  String get oneOnOneTipReviewTitle => 'Review today\'s themes';

  @override
  String get oneOnOneTipReviewBody =>
      'At the end, skim the themes you chose, then finish the session.';

  @override
  String get mashupTipsTitle => 'Mashup tips';

  @override
  String get mashupTipCombineTitle => 'Combine the axes';

  @override
  String get mashupTipCombineBody =>
      'Spin topic, angle, and twist to build a fresh prompt. Choose which axes to use before you start.';

  @override
  String get mashupTipLockTitle => 'Re-spin part of it';

  @override
  String get mashupTipLockBody =>
      'Lock axes you like and re-spin the rest to keep direction while exploring variations.';

  @override
  String get mashupTipTurnTitle => 'Take turns';

  @override
  String get mashupTipTurnBody =>
      'With multiple players, talk through the prompt, then pass to the next person.';

  @override
  String get presetModeBingo => 'Bingo';

  @override
  String get presetSummaryBingoFlip => 'Flip';

  @override
  String get presetModeSectionBingo => 'Bingo';

  @override
  String get presetSaveDialogHintBingo => 'e.g. Casual 4, line bingo';

  @override
  String get presetSectionLabel => 'My presets';

  @override
  String get presetQuickStartLabel => 'Recent presets';

  @override
  String get presetSeeAll => 'See all';

  @override
  String get presetLibraryTitle => 'Presets';

  @override
  String get presetLibraryEmpty =>
      'No saved presets yet.\nSave from a session setup screen.';

  @override
  String get presetModeOneOnOne => '1-on-1';

  @override
  String get presetModeSectionOneOnOne => '1ON1';

  @override
  String get presetModeGroupDiscussion => 'Group discussion';

  @override
  String get presetModeSectionGroupDiscussion => 'GROUP DISCUSSION';

  @override
  String get presetModeValueCards => 'Values';

  @override
  String get presetModeSectionValueCards => 'VALUES';

  @override
  String presetSummaryPlayers(int count) {
    return '$count players';
  }

  @override
  String presetSummaryCategories(int count) {
    return '$count categories';
  }

  @override
  String get presetSummaryAllCategories => 'All categories';

  @override
  String get presetInvalidConfigError =>
      'Select at least one category before saving';

  @override
  String get presetSaveDialogHintGroupDiscussion => 'e.g. Weekly team · Ethics';

  @override
  String get presetSaveDialogHintValueCards => 'e.g. Team values · 4 people';

  @override
  String get presetModeDice => 'Dice';

  @override
  String get presetModeSectionDice => 'DICE';

  @override
  String get presetSummaryDiceCustom => 'Custom 6 faces';

  @override
  String get presetSaveDialogHintDice => 'e.g. Friday night · custom themes';

  @override
  String get presetDeleteHint => 'Long press a preset to delete';

  @override
  String get presetQuickStartDeleteHint =>
      'To delete, open Presets (📑) in the header and long-press';

  @override
  String get presetSave => 'Save preset';

  @override
  String get presetSaveDialogTitle => 'Preset name';

  @override
  String get presetSaveDialogHint => 'e.g. Weekly 1-on-1 · Lite';

  @override
  String get presetSavedMessage => 'Preset saved';

  @override
  String get presetSavedSectionTitle => 'Saved';

  @override
  String get presetEmptyNameError => 'Enter a name';

  @override
  String presetMaxReachedError(int max) {
    return 'You can save up to $max presets';
  }

  @override
  String get presetDelete => 'Delete';

  @override
  String get presetDeleteConfirmTitle => 'Delete preset';

  @override
  String presetDeleteConfirmMessage(String name) {
    return 'Delete \"$name\"?';
  }

  @override
  String get deckOneOnOne => 'Growth Dialogue';

  @override
  String get deckOneOnOneDesc =>
      'For 1-on-1s. Talk about future, blockers, and what you want to grow—without evaluation.';

  @override
  String get deckRetrospective => 'Retrospective';

  @override
  String get deckRetrospectiveDesc =>
      'As a team. Reflect on what went well, improvements, and learnings';

  @override
  String get deckIceBreaker => 'Icebreaker';

  @override
  String get deckIceBreakerDesc => 'To warm up. Light topics to break the ice';

  @override
  String get themeTrust => 'Value trust and relationships';

  @override
  String get themeChallenge => 'Embrace challenges';

  @override
  String get themeGratitude => 'Express gratitude';

  @override
  String get themeFeedback => 'Welcome feedback';

  @override
  String get themeFlexibility => 'Stay flexible';

  @override
  String get themeResponsibility => 'Take responsibility';

  @override
  String get themeGrowth => 'Keep growing';

  @override
  String get themeWorkLifeBalance => 'Value work-life balance';

  @override
  String get themeCollaboration => 'Work together';

  @override
  String get themeTransparency => 'Share information openly';

  @override
  String get themeWeeklyHighlight => 'Weekly highlight';

  @override
  String get themeTodayGoal => 'Today\'s goal';

  @override
  String get themeBlocker => 'Something blocking you';

  @override
  String get themeCurrentMood => 'Current mood';

  @override
  String get themeOneWord => 'One word for today';

  @override
  String get themeWellDone => 'Something that went well';

  @override
  String get themeStruggle => 'Something you\'re struggling with';

  @override
  String get themeWantToGrow => 'Something you want to grow in';

  @override
  String get themeFeedbackWant => 'Something you want feedback on';

  @override
  String get themeGoodPoint => 'What went well';

  @override
  String get themeImprovePoint => 'What to improve';

  @override
  String get themeLearnings => 'What we learned';

  @override
  String get themeNextAction => 'Next action';

  @override
  String get themeThanks => 'Thanks';

  @override
  String get themeHonesty => 'Value honesty';

  @override
  String get themeInnovation => 'Try new approaches';

  @override
  String get themeStability => 'Value stability';

  @override
  String get themeAutonomy => 'Decide on your own';

  @override
  String get themeCommunity => 'Value team and community';

  @override
  String get themeQuality => 'Prioritize quality';

  @override
  String get themeSpeed => 'Value speed';

  @override
  String get themeCustomerFirst => 'Put customers first';

  @override
  String get themeLearning => 'Keep learning';

  @override
  String get themeBalance => 'Seek balance';

  @override
  String get themeCreativity => 'Value creativity';

  @override
  String get themeEmpathy => 'Empathize with others';

  @override
  String get themeConsistency => 'Stay consistent';

  @override
  String get themeRespect => 'Respect diversity';

  @override
  String get themeValuePriority => 'Prioritize what matters';

  @override
  String get themeValueIntegrity => 'Act on your beliefs';

  @override
  String get themeProbLogical1 =>
      'Sales are down 30% month-over-month. Classify possible causes in a MECE way.';

  @override
  String get themeProbLogical2 =>
      'Between initiative A and B, which should be prioritized? Explain with three decision axes.';

  @override
  String get themeProbLogical3 =>
      'You \"efficientized with AI,\" but outcomes didn\'t improve. What would you break down and investigate?';

  @override
  String get themeProbLogical4 =>
      'How would you decide on entering a new business in one minute? What minimum information is required?';

  @override
  String get themeProbLogical5 =>
      'Customer complaints are increasing. Prioritize where to start first.';

  @override
  String get themeProbLogical6 =>
      'Team productivity is dropping. What would you investigate to identify the bottleneck?';

  @override
  String get themeProbLogical7 =>
      'You are told to cut costs by 20%. Explain logically which categories to reduce first.';

  @override
  String get themeProbLogical8 =>
      'Data from plan A and B conflict. Which do you trust, and by what criteria?';

  @override
  String get themeProbLogical9 =>
      'A project is close to going off the rails. Who do you report to first, what do you report, and in what order?';

  @override
  String get themeProbLogical10 =>
      'Explain structurally why someone is \'busy but not delivering outcomes,\' and propose actions.';

  @override
  String get themeProbCreative1 =>
      'Come up with three businesses that turn waiting time into value.';

  @override
  String get themeProbCreative2 =>
      'If AI agents handled half of your company\'s work, what would you redesign first?';

  @override
  String get themeProbCreative3 =>
      'If you had to take a strategy completely opposite to competitors, what would you do?';

  @override
  String get themeProbCreative4 =>
      'How will your profession change in 10 years? What idea can leverage that change?';

  @override
  String get themeProbCreative5 =>
      'How would you redesign your service for children?';

  @override
  String get themeProbCreative6 =>
      'List five zero-budget ways to raise employees\' appetite to learn.';

  @override
  String get themeProbCreative7 =>
      'Turn a failed project into an asset. What ideas do you have?';

  @override
  String get themeProbCreative8 =>
      'Borrow one business model from another industry and apply it to your company.';

  @override
  String get themeProbCreative9 =>
      'Assuming chronic labor shortages, how do you keep service quality without more headcount?';

  @override
  String get themeProbCreative10 =>
      'If your price became 10x higher, what would need to change?';

  @override
  String get themeProbFermi1 =>
      'How many people use a major downtown transit hub in your country in one day?';

  @override
  String get themeProbFermi2 => 'How many office chairs exist in your country?';

  @override
  String get themeProbFermi3 =>
      'How many total characters are written in employee emails/chats in one year at your company?';

  @override
  String get themeProbFermi4 =>
      'How many traffic lights are in your country\'s capital region?';

  @override
  String get themeProbFermi5 =>
      'How many cups of coffee are consumed per day in your country?';

  @override
  String get themeProbFermi6 =>
      'How many ready-to-eat meals are discarded daily by retailers in your country?';

  @override
  String get themeProbFermi7 =>
      'How much electricity is used in one year by your office and its data usage?';

  @override
  String get themeProbFermi8 =>
      'What is the total taxi driving distance per day in a major city you know well?';

  @override
  String get themeProbFermi9 =>
      'What is the combined battery capacity (Wh) of all smartphones in your country?';

  @override
  String get themeProbFermi10 =>
      'Right now, how many people are in meetings in your time zone?';

  @override
  String get themeProbDilemma1 =>
      'A high performer lacks collaboration. Keep or remove? Define your criteria.';

  @override
  String get themeProbDilemma2 =>
      'Deadline certainty vs quality protection: which do you choose, and under what conditions?';

  @override
  String get themeProbDilemma3 =>
      'Your manager\'s decision is clearly wrong. How do you act?';

  @override
  String get themeProbDilemma4 =>
      'Short-term profit vs long-term brand. How do you prioritize when trade-offs emerge?';

  @override
  String get themeProbDilemma5 =>
      'AI can speed up evaluation and hiring, but bias may remain. How do you handle that?';

  @override
  String get themeProbDilemma6 =>
      'Telling the truth may hurt a person, but silence may hurt the organization. What do you do?';

  @override
  String get themeProbDilemma7 =>
      'Who would you promote: a highly capable but overly assertive report, or a sincere but slower-growing one?';

  @override
  String get themeProbDilemma8 =>
      'Choose between A (20% success chance, big upside) and B (almost certain, limited upside). Which do you take?';

  @override
  String get themeProbDilemma9 =>
      'Reporting your own mistake may lower team evaluation. What do you do?';

  @override
  String get themeProbDilemma10 =>
      'Resources are limited. Prioritize existing customer satisfaction or new customer acquisition?';

  @override
  String get themeSocGeo1 =>
      'When major-power rivalry intensifies, should companies align with one economic bloc or stay multi-aligned?';

  @override
  String get themeSocGeo2 =>
      'Are tariffs and trade wars a way to protect nations—or a mistake that makes everyone poorer?';

  @override
  String get themeSocGeo3 =>
      'How far should semiconductor and critical-materials sourcing shift toward allies and partners?';

  @override
  String get themeSocGeo4 =>
      'If a major regional war drags on, what lasting effects hit global business?';

  @override
  String get themeSocGeo5 =>
      'Is friend-shoring (trading mainly with allies) a realistic strategy?';

  @override
  String get themeSocGeo6 =>
      'When energy and critical-mineral supply stays uncertain, how should firms prepare?';

  @override
  String get themeSocGeo7 =>
      'If trust in the UN and WTO weakens, what upholds international order?';

  @override
  String get themeSocGeo8 =>
      'How far should society accept private-sector entry into defense and security industries?';

  @override
  String get themeSocGeo9 =>
      'Is the rise of the Global South a chance or a threat for the world?';

  @override
  String get themeSocGeo10 =>
      'Does \"stay friendly with everyone\" diplomacy still work in practice?';

  @override
  String get themeSocAiGap1 =>
      'Will AI benefits concentrate in countries and firms that already hold capital and tech?';

  @override
  String get themeSocAiGap2 =>
      'When an AI agent makes a work decision that causes harm, who should be accountable?';

  @override
  String get themeSocAiGap3 =>
      'If hiring, lending, and diagnosis are decided by AI, is that fair—or dangerous?';

  @override
  String get themeSocAiGap4 =>
      'Could a few firms controlling foundation AI become a threat to democracy?';

  @override
  String get themeSocAiGap5 =>
      'Who should regulate AI that crosses borders—governments, global bodies, or firms themselves?';

  @override
  String get themeSocAiGap6 =>
      'If junior work is automated by AI, how should societies design the next generation\'s skill path?';

  @override
  String get themeSocAiGap7 =>
      'Can rising power and water demand from AI data centers coexist with climate goals?';

  @override
  String get themeSocAiGap8 =>
      'When AI-generated misinformation is everyday, how do we create trustworthy information?';

  @override
  String get themeSocAiGap9 =>
      'If more countries use AI for military and surveillance, can international rules still be built?';

  @override
  String get themeSocAiGap10 =>
      'In 10 years, how will the gap between those with AI and those without change?';

  @override
  String get themeSocClimate1 =>
      'Is a carbon border tax on products from climate-laggard countries fair?';

  @override
  String get themeSocClimate2 =>
      'Is concentration of renewable and battery supply chains in a few countries an acceptable risk?';

  @override
  String get themeSocClimate3 =>
      'Are most corporate ESG reports mostly greenwashing?';

  @override
  String get themeSocClimate4 =>
      'How should wealthier countries receive people displaced by climate disasters?';

  @override
  String get themeSocClimate5 =>
      'Can economic growth and decarbonization truly happen together?';

  @override
  String get themeSocClimate6 =>
      'Mitigation vs adaptation: where should today\'s investment lean more?';

  @override
  String get themeSocClimate7 =>
      'Should rich and poor countries bear the same climate responsibility?';

  @override
  String get themeSocClimate8 => 'Should nuclear power count as green energy?';

  @override
  String get themeSocClimate9 =>
      'If net-zero by 2050 fails, how do we explain that to the next generation?';

  @override
  String get themeSocClimate10 =>
      'If you could execute one climate action today, what would it be?';

  @override
  String get themeSocDemocracy1 =>
      'Support or oppose heavier taxes on the wealthy to reduce inequality?';

  @override
  String get themeSocDemocracy2 =>
      'Do social algorithms weaken democracy—or strengthen it?';

  @override
  String get themeSocDemocracy3 =>
      'If AI-generated fakes and impersonation skew an election, is the result still legitimate?';

  @override
  String get themeSocDemocracy4 =>
      'Where is the line between strong leadership and authoritarian rule?';

  @override
  String get themeSocDemocracy5 =>
      'Should people who deliberately spread falsehoods face legal penalties?';

  @override
  String get themeSocDemocracy6 =>
      'Are giant platforms public speech spaces—or media companies that need regulation?';

  @override
  String get themeSocDemocracy7 =>
      'What can individuals and institutions each do to escape echo chambers?';

  @override
  String get themeSocDemocracy8 =>
      'Why is anger at elites rising in many countries—and what\'s the root cause?';

  @override
  String get themeSocDemocracy9 =>
      'When powerful countries \"promote democracy\" abroad, is that usually goodwill?';

  @override
  String get themeSocDemocracy10 =>
      'What deepens social division most—media, politicians, or algorithms?';

  @override
  String get themeSocJapanDecline1 =>
      'If the working-age population halved in one generation where you live, would your role likely still exist?';

  @override
  String get themeSocJapanDecline2 =>
      'Which policy would most raise birth rates—or should governments avoid trying to engineer that number?';

  @override
  String get themeSocJapanDecline3 =>
      'If population decline were framed as an opportunity, what would you invest in first?';

  @override
  String get themeSocJapanDecline4 =>
      'Is it sustainable for workers to keep funding elder care through payroll taxes and premiums?';

  @override
  String get themeSocJapanDecline5 =>
      'Raising the statutory retirement age substantially: support or oppose—and why?';

  @override
  String get themeSocJapanDecline6 =>
      'How should society treat people who choose not to have children?';

  @override
  String get themeSocJapanDecline7 =>
      'Are child tax credits and parenting benefits \"fair\" to people without children?';

  @override
  String get themeSocJapanDecline8 =>
      'If care and monitoring shift to technology, how does the family\'s role change?';

  @override
  String get themeSocJapanDecline9 =>
      'Is \"have fewer children, raise them with more support\" a sound society-wide approach?';

  @override
  String get themeSocJapanDecline10 =>
      'At age 80, what kind of society do you want to help build for the next generation?';

  @override
  String get themeSocJapanImmigration1 =>
      'Using immigration to fill labor gaps—your honest take on upside and downside?';

  @override
  String get themeSocJapanImmigration2 =>
      'Who should pay for schooling children who arrive without speaking the local language?';

  @override
  String get themeSocJapanImmigration3 =>
      'Why might highly skilled migrants avoid your country—and what would change their minds?';

  @override
  String get themeSocJapanImmigration4 =>
      'Supporting immigration in polls but not wanting newcomers nearby—what explains the gap?';

  @override
  String get themeSocJapanImmigration5 =>
      'If immigration rises to offset low birth rates, how does national identity change?';

  @override
  String get themeSocJapanImmigration6 =>
      'What does \"national character\" mean today—preserve it or update it?';

  @override
  String get themeSocJapanImmigration7 =>
      'What institutions and culture make multicultural teams actually work?';

  @override
  String get themeSocJapanImmigration8 =>
      'When immigration becomes a wedge issue, what should other countries learn from those cases?';

  @override
  String get themeSocJapanImmigration9 =>
      'Restricting non-citizen purchases of land and critical infrastructure: support or oppose?';

  @override
  String get themeSocJapanImmigration10 =>
      'If your country were far more multicultural in 50 years, would that be mostly positive or risky?';

  @override
  String get themeSocJapanWork1 =>
      'If AI doubles individual productivity, how should evaluation, pay, and staffing change?';

  @override
  String get themeSocJapanWork2 =>
      'Are large-scale cohort hiring and long-tenure employment models still fit for purpose?';

  @override
  String get themeSocJapanWork3 =>
      'Same output in fewer hours—should pay and recognition match longer-hour peers?';

  @override
  String get themeSocJapanWork4 =>
      'How far should firms support talent moves into growth fields like AI, semiconductors, and care?';

  @override
  String get themeSocJapanWork5 =>
      'Passion-as-pay (\"do it for the mission\"): why does it persist—and whose job is it to end it?';

  @override
  String get themeSocJapanWork6 =>
      'Managers earning less than star individual contributors: unfair, fine, or context-dependent?';

  @override
  String get themeSocJapanWork7 =>
      'Preventing burnout: primarily the employer, the individual—or genuinely shared?';

  @override
  String get themeSocJapanWork8 =>
      'Remote vs office: where is collaboration actually better—and who gets to decide?';

  @override
  String get themeSocJapanWork9 =>
      'Who should fairly bear the cost and time of reskilling—employer, worker, or both?';

  @override
  String get themeSocJapanWork10 =>
      'In a decade, will standard full-time employment still be the default career path?';

  @override
  String get themeSocJapanLocal1 =>
      'If public transit shrinks in a region, do residents still deserve guaranteed everyday mobility?';

  @override
  String get themeSocJapanLocal2 =>
      'A school closes for lack of children—what should happen to the site?';

  @override
  String get themeSocJapanLocal3 =>
      'Can remote work revitalize smaller cities and towns, or is that oversold?';

  @override
  String get themeSocJapanLocal4 =>
      'Should micro-communities get the same public-service bundle as large cities?';

  @override
  String get themeSocJapanLocal5 =>
      'Higher public burden for aging infrastructure and disaster resilience—support or oppose?';

  @override
  String get themeSocJapanLocal6 =>
      'Is urbanization a problem to fix—or an efficient sorting mechanism?';

  @override
  String get themeSocJapanLocal7 =>
      'Are data centers and renewable facilities in regional areas an opportunity or a burden?';

  @override
  String get themeSocJapanLocal8 =>
      'Labeling shrinking communities as \"at risk of decline\": help or harmful stigma?';

  @override
  String get themeSocJapanLocal9 =>
      'What minimum conditions would you need to move from a major metro to a rural or small-town area?';

  @override
  String get themeSocJapanLocal10 =>
      'Who owns fixing regional decline—national government, regions, firms, or individuals?';

  @override
  String valuePlayerTurn(String displayName) {
    return '$displayName\'s turn';
  }

  @override
  String get valueDiscardPrompt =>
      'Tap the card furthest from your values to discard';

  @override
  String get valueRankPrompt =>
      'Rank the 6 cards by importance (top = keep, bottom = discard)';

  @override
  String get valueConfirmRanking => 'Confirm and discard';

  @override
  String get valueDiscardLabel => 'Discard';

  @override
  String valuePlayerFinalCards(String displayName) {
    return '$displayName\'s 5 remaining cards';
  }

  @override
  String get valueNext => 'Next';

  @override
  String get valueGameComplete => 'Well done!';

  @override
  String get valueSessionCompleteAndBack => 'Well done, back to session';

  @override
  String get valueSharePrompt =>
      'Show your 5 remaining cards and share with everyone';

  @override
  String get valuePlayerCount => 'Number of participants';

  @override
  String get valueStart => 'Start';

  @override
  String get valueBackToDeck => 'Back to deck selection';

  @override
  String get valueDrawCard => 'Draw 1 card from pile';

  @override
  String valueRound(int current) {
    return 'Round $current/5';
  }

  @override
  String get valueTutorialTooltip => 'Tutorial';

  @override
  String get valueTutorialPage1Title => 'Choose players and start';

  @override
  String get valueTutorialPage1Body =>
      'Play with 2–10 players. Choose the number and tap \"Start\" to deal cards and begin the game.';

  @override
  String get valueTutorialPage2Title => 'Discard one, rank the six';

  @override
  String get valueTutorialPage2Body =>
      'Each round, draw 1 card. At 6 cards, discard the one furthest from your values, then rank the rest and confirm.';

  @override
  String get valueTutorialPage3Title => 'After 5 rounds, share your 5';

  @override
  String get valueTutorialPage3Body =>
      'After 5 rounds, each player has 5 cards left. Show them and share why you kept those cards.';

  @override
  String get errorDataLoadTitle => 'Failed to load data';

  @override
  String get errorDataLoadMessage =>
      'Could not load question data. Please try again later.';

  @override
  String get retry => 'Retry';

  @override
  String get dismiss => 'Dismiss';

  @override
  String get showModeSelectionAtStartup => 'Show mode selection at startup';

  @override
  String get showModeSelectionAtStartupDone =>
      'Done. Mode selection will show on next launch.';
}
